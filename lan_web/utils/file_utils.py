"""Утилиты для работы с файлами"""
from io import BytesIO
import zipfile
from pathlib import Path


def read_file_as_txt_bytes(path: Path) -> bytes:
    """Читает файл и возвращает как байты в UTF-8"""
    try:
        text = path.read_text(encoding="utf-8")
        return text.encode("utf-8")
    except Exception:
        data = path.read_bytes()
        try:
            text = data.decode("utf-8", errors="replace")
        except Exception:
            text = data.hex(" ")
        return text.encode("utf-8")


def build_logs_archive_bytes(logs_dir: Path) -> bytes:
    """Создает ZIP архив с логами"""
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in logs_dir.rglob("*"):
            if p.is_file():
                zf.write(p, arcname=p.relative_to(logs_dir))
    return buffer.getvalue()
