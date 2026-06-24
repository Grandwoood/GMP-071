"""Единая настройка технического логирования проекта.

Логирование управляется параметром [DEFAULT] logs в config.ini:
- logs = true  -> технические сообщения пишутся в logs/technical/*.log;
- logs = false -> запись технических логов в файл отключена.
"""
from __future__ import annotations

import builtins
import logging
from configparser import ConfigParser
from datetime import datetime
from pathlib import Path

_ORIGINAL_PRINT = builtins.print
_PRINT_PATCHED = False

_TRUE_VALUES = {"1", "true", "yes", "on", "y", "да", "вкл"}
_FALSE_VALUES = {"0", "false", "no", "off", "n", "нет", "выкл"}


def _read_config(config_path: str | Path = "config.ini") -> ConfigParser:
    parser = ConfigParser()
    path = Path(config_path)
    if not path.exists():
        return parser

    for encoding in ("utf-8", "cp1251", "cp866", "latin-1"):
        try:
            parser.read(path, encoding=encoding)
            return parser
        except UnicodeDecodeError:
            continue
        except Exception:
            return parser
    return parser


def _bool_from_config(parser: ConfigParser, key: str, fallback: bool) -> bool:
    try:
        raw = str(parser.get("DEFAULT", key, fallback=str(fallback))).strip().lower()
    except Exception:
        return fallback
    if raw in _TRUE_VALUES:
        return True
    if raw in _FALSE_VALUES:
        return False
    return fallback


def _resolve_logs_root(parser: ConfigParser, config_path: str | Path) -> Path:
    """Возвращает корневую папку logs относительно config.ini."""
    try:
        raw = str(parser.get("DEFAULT", "WEB_LOGS_DIR", fallback="logs")).strip() or "logs"
    except Exception:
        raw = "logs"

    path = Path(raw)
    if not path.is_absolute():
        base_dir = Path(config_path).resolve().parent if Path(config_path).exists() else Path.cwd()
        path = base_dir / path
    return path.resolve()


def _technical_logs_dir_from_config(parser: ConfigParser, config_path: str | Path) -> Path:
    """Папка именно для технических логов внутри общей директории logs."""
    try:
        raw = str(parser.get("DEFAULT", "WEB_TECHNICAL_LOGS_DIR", fallback="")).strip()
    except Exception:
        raw = ""

    if raw:
        path = Path(raw)
        if not path.is_absolute():
            base_dir = Path(config_path).resolve().parent if Path(config_path).exists() else Path.cwd()
            path = base_dir / path
        return path.resolve()

    return _resolve_logs_root(parser, config_path) / "technical"


def get_technical_logs_dir(config_path: str | Path = "config.ini") -> Path:
    """Возвращает папку, куда будут записываться технические .log файлы."""
    parser = _read_config(config_path)
    return _technical_logs_dir_from_config(parser, config_path)


def _remove_technical_handlers(root_logger: logging.Logger) -> None:
    for handler in list(root_logger.handlers):
        if getattr(handler, "_technical_logging_handler", False):
            root_logger.removeHandler(handler)
            try:
                handler.close()
            except Exception:
                pass


def _technical_print(*args, **kwargs) -> None:
    """Обычный print в консоль + копия сообщения в технический лог."""
    _ORIGINAL_PRINT(*args, **kwargs)
    try:
        sep = kwargs.get("sep", " ")
        message = sep.join(str(arg) for arg in args)
        if message.strip():
            logging.getLogger("technical.print").info(message)
    except Exception:
        pass


def _patch_print() -> None:
    global _PRINT_PATCHED
    if not _PRINT_PATCHED:
        builtins.print = _technical_print
        _PRINT_PATCHED = True


def _restore_print() -> None:
    global _PRINT_PATCHED
    if _PRINT_PATCHED:
        builtins.print = _ORIGINAL_PRINT
        _PRINT_PATCHED = False



def write_technical_log(level: str, logger_name: str, message: str, config_path: str | Path = "config.ini") -> bool:
    """Надёжно пишет строку прямо в технический .log файл.

    Используется для диагностических сообщений, которые нельзя потерять из-за
    того, что стандартный logging ещё не был настроен или был переопределён.
    Уважает параметр [DEFAULT] logs: при logs = false файл не создаётся.
    """
    parser = _read_config(config_path)
    if not _bool_from_config(parser, "logs", True):
        return False

    try:
        logs_dir = _technical_logs_dir_from_config(parser, config_path)
        logs_dir.mkdir(parents=True, exist_ok=True)
        log_file = logs_dir / f"technical_{datetime.now().strftime('%Y-%m-%d')}.log"
        level_name = str(level or "INFO").upper()
        name = str(logger_name or "technical")
        text = str(message or "")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with log_file.open("a", encoding="utf-8") as fh:
            fh.write(f"{timestamp} [{level_name}] {name}: {text}\n")
        return True
    except Exception:
        return False


def setup_technical_logging(config_path: str | Path = "config.ini") -> bool:
    """Настраивает техническое логирование и возвращает True, если файл включён."""
    parser = _read_config(config_path)
    logs_enabled = _bool_from_config(parser, "logs", True)
    logs_dir = _technical_logs_dir_from_config(parser, config_path)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    _remove_technical_handlers(root_logger)

    if not logs_enabled:
        _restore_print()
        # Обработчик нужен, чтобы logging.error() не включал автоматический вывод в stderr.
        if not root_logger.handlers:
            null_handler = logging.NullHandler()
            null_handler._technical_logging_handler = True
            root_logger.addHandler(null_handler)
        return False

    logs_dir.mkdir(parents=True, exist_ok=True)
    log_file = logs_dir / f"technical_{datetime.now().strftime('%Y-%m-%d')}.log"
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    ))
    file_handler._technical_logging_handler = True
    root_logger.addHandler(file_handler)

    _patch_print()
    logging.getLogger("technical").info("Техническое логирование включено: %s", log_file)
    return True
