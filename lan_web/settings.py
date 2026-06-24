"""Настройки встроенного веб-интерфейса из config.ini ([DEFAULT])."""
from __future__ import annotations

import os
from configparser import ConfigParser
from pathlib import Path
from .services.network import get_local_ip
from lan_web.services.network import get_local_ip

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent


def _resolve_config_path() -> Path:
    candidates = [
        Path.cwd() / "config.ini",
        PROJECT_DIR / "config.ini",
    ]
    for path in candidates:
        if path.exists():
            return path
    return PROJECT_DIR / "config.ini"


CONFIG_PATH = _resolve_config_path()
CONFIG_DIR = CONFIG_PATH.resolve().parent


def _read_config() -> ConfigParser:
    parser = ConfigParser()
    if CONFIG_PATH.exists():
        for encoding in ("utf-8", "cp1251", "cp866", "latin-1"):
            try:
                parser.read(CONFIG_PATH, encoding=encoding)
                break
            except UnicodeDecodeError:
                continue
    return parser


_CONFIG = _read_config()
_DEFAULTS = _CONFIG["DEFAULT"] if _CONFIG.defaults() or _CONFIG.has_section("DEFAULT") else {}


def _cfg(key: str, fallback: str = "") -> str:
    env_value = os.getenv(key)
    if env_value not in (None, ""):
        return env_value
    return _DEFAULTS.get(key, fallback)


def _cfg_int(key: str, fallback: int) -> int:
    raw = _cfg(key, str(fallback)).strip()
    try:
        return int(raw)
    except Exception:
        return fallback


def _cfg_path(key: str, fallback: str) -> Path:
    raw = _cfg(key, fallback).strip() or fallback
    path = Path(raw)
    if not path.is_absolute():
        path = CONFIG_DIR / path
    return path.resolve()


HOST = _cfg("WEB_HOST", "0.0.0.0")
LAN_IP = _cfg("WEB_LAN_IP", get_local_ip())
HTTP_PORT = _cfg_int("WEB_PORT", 8765)
PRESSURE_TREND_LIMIT = max(5, _cfg_int("WEB_PRESSURE_TREND_LIMIT", 180))
WIND_SECTOR_HISTORY_LIMIT = max(5, _cfg_int("WEB_WIND_SECTOR_HISTORY_LIMIT", 600))
# При опросе раз в секунду 120 точек соответствуют 2 минутам.
WIND_SECTOR_2MIN_HISTORY_LIMIT = max(5, _cfg_int("WEB_WIND_SECTOR_2MIN_HISTORY_LIMIT", 120))

LOGS_DIR = _cfg_path("WEB_LOGS_DIR", "logs")
VIDEO_DIR = _cfg_path("WEB_CAMERA_VIDEO_DIR", str(Path("logs") / "videos"))
SNAPSHOTS_DIR = _cfg_path("WEB_CAMERA_SNAPSHOTS_DIR", str(Path("logs") / "snapshots"))

RECORDING_DURATION = max(0, _cfg_int("WEB_CAMERA_RECORDING_DURATION", 300))
DEFAULT_CAMERA_URL = _cfg("WEB_CAMERA_DEFAULT_URL", "rtsp://192.168.2.55/stream1")
DEFAULT_CAMERA_USERNAME = _cfg("WEB_CAMERA_DEFAULT_USERNAME", "")
DEFAULT_CAMERA_PASSWORD = _cfg("WEB_CAMERA_DEFAULT_PASSWORD", "")
DEFAULT_CAMERA_CODEC = _cfg("WEB_CAMERA_DEFAULT_CODEC", "mp4v")

LOGS_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_DIR.mkdir(parents=True, exist_ok=True)
SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
