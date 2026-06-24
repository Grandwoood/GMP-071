"""Сервис для работы с логами."""
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import shutil

from ..settings import LOGS_DIR

MAX_LOG_PREVIEW_BYTES = 300_000
TECHNICAL_LOGS_FOLDER_NAME = "technical"


def _copy_legacy_technical_logs(technical_dir: Path) -> None:
    """Копирует старые technical_*.log из корня logs в logs/technical."""
    try:
        for old_log in LOGS_DIR.glob("technical_*.log"):
            if not old_log.is_file():
                continue
            target = technical_dir / old_log.name
            if not target.exists():
                shutil.copy2(old_log, target)
    except Exception:
        # Ошибка переноса старых файлов не должна мешать работе веб-интерфейса.
        pass


def ensure_logs_dir() -> None:
    """Создает директорию логов и служебные подпапки."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    technical_dir = LOGS_DIR / TECHNICAL_LOGS_FOLDER_NAME
    technical_dir.mkdir(parents=True, exist_ok=True)
    _copy_legacy_technical_logs(technical_dir)

    sample_1 = LOGS_DIR / "system.log"
    sample_2 = LOGS_DIR / f"meteo_{datetime.now().strftime('%Y-%m-%d')}.txt"
    sample_3 = LOGS_DIR / "network" / "udp.log"
    sample_3.parent.mkdir(parents=True, exist_ok=True)

    if not sample_1.exists():
        sample_1.write_text(
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} SYSTEM START\n"
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} HTTP SERVER ONLINE\n"
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UDP CHANNEL ONLINE\n",
            encoding="utf-8"
        )

    if not sample_2.exists():
        sample_2.write_text(
            "TEMP=23.4;HUM=64.2;DEW=16.1\n"
            "$WIMWV,240,R,5.5,M,A*12\n"
            "1LDB213,1090.35HPA,1298.420QFE,1194.36QNH,1.97HPA*33\n",
            encoding="utf-8"
        )

    if not sample_3.exists():
        sample_3.write_text(
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} RX packet 1\n"
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} RX packet 2\n"
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} RX packet 3\n",
            encoding="utf-8"
        )


def _safe_resolve(rel_path: str = "") -> Path:
    ensure_logs_dir()
    requested = (LOGS_DIR / rel_path).resolve()
    root = LOGS_DIR.resolve()
    try:
        requested.relative_to(root)
    except ValueError as exc:
        raise ValueError("Недопустимый путь") from exc
    return requested


def safe_log_path(rel_path: str) -> Path:
    """Проверяет безопасность пути к файлу лога."""
    requested = _safe_resolve(rel_path)
    if not requested.exists() or not requested.is_file():
        raise FileNotFoundError("Файл не найден")
    return requested


def safe_log_dir(rel_path: str = "") -> Path:
    """Проверяет безопасность пути к директории логов."""
    requested = _safe_resolve(rel_path)
    if not requested.exists() or not requested.is_dir():
        raise FileNotFoundError("Папка не найдена")
    return requested


def _fmt_mtime(path: Path) -> str:
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")


def _decode_log_bytes(data: bytes) -> str:
    """Декодирует содержимое лога в читаемый текст."""
    for encoding in ("utf-8", "cp1251", "cp866", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def read_log_content(rel_path: str, max_bytes: int = MAX_LOG_PREVIEW_BYTES) -> Dict[str, Any]:
    """Возвращает текстовое содержимое выбранного файла лога для просмотра в вебе."""
    path = safe_log_path(rel_path)
    stat = path.stat()
    safe_limit = max(10_000, min(int(max_bytes or MAX_LOG_PREVIEW_BYTES), 2_000_000))
    truncated = stat.st_size > safe_limit

    with path.open("rb") as fh:
        if truncated:
            fh.seek(-safe_limit, 2)
        data = fh.read()

    return {
        "name": path.name,
        "relative_path": path.relative_to(LOGS_DIR).as_posix(),
        "size": stat.st_size,
        "modified": _fmt_mtime(path),
        "truncated": truncated,
        "shown_bytes": len(data),
        "content": _decode_log_bytes(data),
    }


def list_log_entries(rel_dir: str = "") -> Dict[str, Any]:
    """Возвращает содержимое текущей папки логов."""
    current_dir = safe_log_dir(rel_dir)
    relative_dir = current_dir.relative_to(LOGS_DIR).as_posix() if current_dir != LOGS_DIR else ""

    folders: List[Dict[str, Any]] = []
    files: List[Dict[str, Any]] = []
    entries: List[Dict[str, Any]] = []

    for entry in sorted(current_dir.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        rel_path = entry.relative_to(LOGS_DIR).as_posix()
        info = {
            "name": entry.name,
            "relative_path": rel_path,
            "modified": _fmt_mtime(entry),
        }
        if entry.is_dir():
            try:
                children_count = sum(1 for _ in entry.iterdir())
            except Exception:
                children_count = 0
            info.update({
                "kind": "folder",
                "children_count": children_count,
                "size": None,
                "suffix": "",
            })
            folders.append(info)
            entries.append(info)
        elif entry.is_file():
            stat = entry.stat()
            info.update({
                "kind": "file",
                "size": stat.st_size,
                "suffix": entry.suffix.lower(),
            })
            files.append(info)
            entries.append(info)

    breadcrumbs = [{"name": "logs", "relative_path": ""}]
    if relative_dir:
        parts = relative_dir.split('/')
        accum = []
        for part in parts:
            accum.append(part)
            breadcrumbs.append({
                "name": part,
                "relative_path": '/'.join(accum),
            })

    if current_dir != LOGS_DIR:
        parent_rel = current_dir.parent.relative_to(LOGS_DIR).as_posix()
        parent_dir = '' if parent_rel == '.' else parent_rel
    else:
        parent_dir = None

    return {
        "directory": str(LOGS_DIR.resolve()),
        "current_dir": relative_dir,
        "display_name": f"logs/{relative_dir}" if relative_dir else "logs",
        "parent_dir": parent_dir,
        "breadcrumbs": breadcrumbs,
        "folders": folders,
        "files": files,
        "entries": entries,
        "technical_dir": TECHNICAL_LOGS_FOLDER_NAME,
    }
