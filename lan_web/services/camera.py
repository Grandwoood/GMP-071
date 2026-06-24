"""Сервис для работы с IP камерой"""
import threading
try:
    import cv2
except Exception:
    cv2 = None
import numpy as np
from typing import Optional, Tuple, Dict, Any
from datetime import datetime
import os
import json
import time
from pathlib import Path

from ..settings import BASE_DIR, VIDEO_DIR, SNAPSHOTS_DIR, RECORDING_DURATION, DEFAULT_CAMERA_URL, DEFAULT_CAMERA_USERNAME, DEFAULT_CAMERA_PASSWORD, DEFAULT_CAMERA_CODEC


class CameraService:
    """Сервис для управления IP камерой"""
    
    def __init__(self):
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_streaming: bool = False
        self.stream_thread: Optional[threading.Thread] = None
        self.recording: bool = False
        self.video_writer: Optional[cv2.VideoWriter] = None
        self.current_frame: Optional[np.ndarray] = None
        self.frame_lock = threading.Lock()
        self.reconnect_attempts: int = 0
        self.max_reconnect_attempts: int = 5
        
        # Таймер для автоматической остановки записи
        self.recording_timer: Optional[threading.Timer] = None
        self.recording_start_time: Optional[datetime] = None
        
        # Настройки - используем значения из config.py
        self.camera_url: str = DEFAULT_CAMERA_URL
        self.username: str = DEFAULT_CAMERA_USERNAME
        self.password: str = DEFAULT_CAMERA_PASSWORD
        self.record_path: str = str(VIDEO_DIR)  # Папка для видео
        self.snapshots_path: str = str(SNAPSHOTS_DIR)  # Папка для снимков
        self.codec: str = DEFAULT_CAMERA_CODEC
        self.recording_duration: int = RECORDING_DURATION  # Длительность записи в секундах
        
        # Альтернативные форматы RTSP
        self.alternative_urls = [
            "rtsp://192.168.2.55/stream1",
            "rtsp://192.168.2.55/stream2",
            "rtsp://192.168.2.55/live",
            "rtsp://192.168.2.55/h264",
            "rtsp://192.168.2.55/mpeg4",
            "rtsp://192.168.2.55/onvif1",
            "rtsp://192.168.2.55/onvif2",
            "rtsp://192.168.2.55:554/stream1",
        ]
        
        # Статистика
        self.frame_count: int = 0
        self.last_fps_time: float = time.time()
        self.current_fps: float = 0.0
        self.width: int = 0
        self.height: int = 0
        self.current_recording_file: Optional[str] = None
        
        # Логи
        self.logs: list = []
        self.cv2 = cv2
        
        # Загрузка настроек
        self.load_config()
        
        # Создаем папки
        os.makedirs(self.record_path, exist_ok=True)
        os.makedirs(self.snapshots_path, exist_ok=True)
    
    def load_config(self) -> None:
        """Загрузка настроек камеры"""
        config_file = BASE_DIR / "camera_config.json"
        try:
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)

                self.camera_url = config.get("camera_url") or self.camera_url
                self.username = config.get("username", self.username)
                self.password = config.get("password", self.password)
                self.record_path = config.get("record_path") or self.record_path
                self.snapshots_path = config.get("snapshots_path") or self.snapshots_path
                self.codec = config.get("codec") or self.codec
                self.recording_duration = int(config.get("recording_duration", self.recording_duration) or self.recording_duration)

                if not os.path.isabs(self.record_path):
                    self.record_path = str((BASE_DIR.parent / self.record_path).resolve())
                if not os.path.isabs(self.snapshots_path):
                    self.snapshots_path = str((BASE_DIR.parent / self.snapshots_path).resolve())

                self.add_log("Настройки камеры загружены", "INFO")
            else:
                self.add_log(f"Используется URL камеры по умолчанию: {self.camera_url}", "INFO")
                self.add_log(f"Длительность записи: {self.recording_duration} сек ({self.recording_duration // 60} мин)", "INFO")
        except Exception as e:
            self.record_path = str(VIDEO_DIR)
            self.snapshots_path = str(SNAPSHOTS_DIR)
            self.recording_duration = RECORDING_DURATION
            self.add_log(f"Ошибка загрузки настроек: {e}", "WARNING")

    def save_config(self) -> bool:
        """Сохранение настроек камеры"""
        config = {
            "camera_url": self.camera_url,
            "username": self.username,
            "password": self.password,
            "record_path": self.record_path,
            "snapshots_path": self.snapshots_path,
            "codec": self.codec,
            "recording_duration": self.recording_duration
        }
        
        config_file = BASE_DIR / "camera_config.json"
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            self.add_log("Настройки камеры сохранены", "INFO")
            return True
        except Exception as e:
            self.add_log(f"Ошибка сохранения настроек: {e}", "ERROR")
            return False
    
    def _build_url(self) -> str:
        """Собирает URL с аутентификацией"""
        url = self.camera_url.strip()
        if self.username and self.password:
            if "://" in url:
                protocol, rest = url.split("://", 1)
                if "@" in rest:
                    rest = rest.split("@", 1)[1]
                return f"{protocol}://{self.username}:{self.password}@{rest}"
        return url
    
    def test_multiple_urls(self) -> Tuple[bool, str]:
        """Проверка нескольких возможных RTSP URL для камеры"""
        if cv2 is None:
            return False, "OpenCV не установлен"
        self.add_log("Поиск работающего RTSP потока...", "INFO")
        
        for url in self.alternative_urls:
            self.add_log(f"Проверка: {url}", "INFO")
            try:
                cap = cv2.VideoCapture()
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)
                cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 3000)
                
                if cap.open(url):
                    ret, frame = cap.read()
                    cap.release()
                    if ret:
                        self.add_log(f"✓ Найден работающий поток: {url}", "INFO")
                        return True, url
                    else:
                        self.add_log(f"✗ Поток открыт, но кадры не приходят", "WARNING")
                else:
                    self.add_log(f"✗ Не удалось открыть поток", "WARNING")
            except Exception as e:
                self.add_log(f"✗ Ошибка при проверке {url}: {e}", "WARNING")
        
        return False, "Не найден работающий RTSP поток"
    
    def connect(self) -> Tuple[bool, str]:
        """Подключение к камере"""
        if cv2 is None:
            return False, "OpenCV не установлен"
        try:
            if self.cap and self.cap.isOpened():
                return False, "Уже подключено"
            
            if self.is_streaming:
                self.is_streaming = False
                if self.stream_thread and self.stream_thread.is_alive():
                    self.stream_thread.join(timeout=2.0)
            
            url = self._build_url()
            self.add_log(f"Подключение к камере: {url}", "INFO")
            
            self.cap = cv2.VideoCapture()
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)
            self.cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000)
            self.cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 3000)
            
            if not self.cap.open(url):
                raise Exception("Не удалось открыть видеопоток")
            
            ret, frame = self.cap.read()
            if not ret or frame is None:
                self.cap.release()
                self.cap = None
                raise Exception("Не удается получить видеопоток")
            
            self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            
            if fps <= 0:
                fps = 30.0
            
            self.add_log(f"Подключено! Разрешение: {self.width}x{self.height}, FPS: {fps}", "INFO")
            
            with self.frame_lock:
                self.current_frame = frame.copy()
            
            self.is_streaming = True
            self.reconnect_attempts = 0
            self.stream_thread = threading.Thread(target=self._stream_worker, daemon=True)
            self.stream_thread.start()
            
            return True, "Подключено успешно"
            
        except Exception as e:
            error_msg = f"Ошибка подключения: {str(e)}"
            self.add_log(error_msg, "ERROR")
            if self.cap:
                self.cap.release()
                self.cap = None
            self.is_streaming = False
            return False, error_msg
    
    def disconnect(self) -> str:
        """Отключение от камеры"""
        self.add_log("Отключение от камеры...", "INFO")
        
        if self.recording:
            self.stop_recording()
        
        self.is_streaming = False
        
        if self.stream_thread and self.stream_thread.is_alive():
            self.stream_thread.join(timeout=2.0)
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        with self.frame_lock:
            self.current_frame = None
        
        self.width = 0
        self.height = 0
        self.current_fps = 0
        self.reconnect_attempts = 0
        
        self.add_log("Отключено", "INFO")
        return "Отключено"
    
    def _stop_recording_callback(self):
        """Callback для автоматической остановки записи"""
        if self.recording:
            self.add_log(f"Автоматическая остановка записи (прошло {self.recording_duration} сек)", "INFO")
            self.stop_recording()
    
    def _reconnect(self) -> bool:
        """Попытка переподключения к камере"""
        self.reconnect_attempts += 1
        
        if self.reconnect_attempts > self.max_reconnect_attempts:
            self.add_log("Превышено максимальное количество попыток переподключения", "ERROR")
            self.is_streaming = False
            return False
        
        self.add_log(f"Попытка переподключения {self.reconnect_attempts}/{self.max_reconnect_attempts}...", "WARNING")
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        time.sleep(2)
        
        try:
            url = self._build_url()
            
            self.cap = cv2.VideoCapture()
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)
            self.cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000)
            self.cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 3000)
            
            if self.cap.open(url):
                ret, frame = self.cap.read()
                if ret and frame is not None:
                    self.add_log("Переподключение успешно", "INFO")
                    self.reconnect_attempts = 0
                    
                    self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    
                    with self.frame_lock:
                        self.current_frame = frame.copy()
                    
                    return True
                else:
                    self.add_log("Поток открыт, но кадры не приходят", "WARNING")
                    self.cap.release()
                    self.cap = None
                    return False
            else:
                self.add_log("Не удалось открыть поток", "WARNING")
                return False
                
        except Exception as e:
            self.add_log(f"Ошибка переподключения: {e}", "ERROR")
            return False
    
    def _stream_worker(self) -> None:
        """Фоновый поток для чтения видеопотока"""
        frame_count_local = 0
        last_time = time.time()
        consecutive_errors = 0
        
        while self.is_streaming:
            try:
                if not self.cap or not self.cap.isOpened():
                    if not self._reconnect():
                        time.sleep(2)
                        continue
                
                ret, frame = self.cap.read()
                
                if ret and frame is not None:
                    consecutive_errors = 0
                    
                    with self.frame_lock:
                        self.current_frame = frame.copy()
                    
                    frame_count_local += 1
                    
                    if self.recording and self.video_writer:
                        try:
                            self.video_writer.write(frame)
                        except Exception as e:
                            self.add_log(f"Ошибка записи кадра: {e}", "ERROR")
                            self.stop_recording()
                    
                    current_time = time.time()
                    if current_time - last_time >= 1.0:
                        self.current_fps = frame_count_local / (current_time - last_time)
                        frame_count_local = 0
                        last_time = current_time
                        
                else:
                    consecutive_errors += 1
                    self.add_log(f"Потеря кадра ({consecutive_errors})", "WARNING")
                    
                    if consecutive_errors >= 5:
                        self.add_log("Слишком много ошибок чтения, пытаемся переподключиться...", "WARNING")
                        if not self._reconnect():
                            time.sleep(2)
                            continue
                        consecutive_errors = 0
                    
            except Exception as e:
                consecutive_errors += 1
                self.add_log(f"Ошибка чтения кадра: {e}", "ERROR")
                
                if consecutive_errors >= 3:
                    self.add_log("Слишком много ошибок, пытаемся переподключиться...", "WARNING")
                    if not self._reconnect():
                        time.sleep(2)
                        continue
                    consecutive_errors = 0
                else:
                    time.sleep(0.1)
            
            time.sleep(0.001)
    
    def start_recording(self, duration: Optional[int] = None) -> Tuple[bool, str]:
        """Начать запись видео"""
        if not self.cap or not self.cap.isOpened():
            return False, "Камера не подключена"
        
        if self.recording:
            return False, "Запись уже идет"
        
        try:
            rec_duration = duration if duration is not None else self.recording_duration
            
            # Используем абсолютный путь
            import os
            record_dir = os.path.abspath(self.record_path)
            os.makedirs(record_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(record_dir, f"recording_{timestamp}.mp4")
            
            self.add_log(f"Сохраняем видео: {filename}", "INFO")
            
            # Определяем кодек
            fourcc = cv2.VideoWriter_fourcc(*self.codec)
            
            # Создаем writer
            self.video_writer = cv2.VideoWriter(filename, fourcc, 20.0, (self.width, self.height))
            
            if not self.video_writer.isOpened():
                raise Exception("Не удалось создать файл записи")
            
            self.recording = True
            self.current_recording_file = filename
            self.recording_start_time = datetime.now()
            
            if rec_duration > 0:
                self.recording_timer = threading.Timer(rec_duration, self._stop_recording_callback)
                self.recording_timer.daemon = True
                self.recording_timer.start()
                self.add_log(f"Начата запись: {filename} (длительность: {rec_duration} сек / {rec_duration // 60} мин)", "INFO")
            else:
                self.add_log(f"Начата запись: {filename} (бесконечная)", "INFO")
            
            return True, filename
            
        except Exception as e:
            self.add_log(f"Ошибка начала записи: {e}", "ERROR")
            if self.video_writer:
                self.video_writer.release()
                self.video_writer = None
            return False, str(e)
    
    def stop_recording(self) -> Tuple[bool, str]:
        """Остановить запись видео"""
        if not self.recording:
            return False, "Запись не активна"
        
        try:
            # Останавливаем таймер
            if self.recording_timer:
                self.recording_timer.cancel()
                self.recording_timer = None
            
            filename = self.current_recording_file
            
            if self.video_writer:
                self.video_writer.release()
                self.video_writer = None
            
            # Рассчитываем продолжительность записи
            duration_str = ""
            if self.recording_start_time:
                duration_seconds = (datetime.now() - self.recording_start_time).total_seconds()
                minutes = int(duration_seconds // 60)
                seconds = int(duration_seconds % 60)
                duration_str = f" (длительность: {minutes} мин {seconds} сек)"
            
            self.recording = False
            self.current_recording_file = None
            self.recording_start_time = None
            
            self.add_log(f"Запись остановлена. Файл: {filename}{duration_str}", "INFO")
            
            return True, filename
            
        except Exception as e:
            self.add_log(f"Ошибка остановки записи: {e}", "ERROR")
            return False, str(e)
    
    def set_recording_duration(self, duration: int) -> None:
        """Установить длительность записи"""
        self.recording_duration = duration
        self.save_config()
        self.add_log(f"Длительность записи установлена: {duration} сек ({duration // 60} мин)", "INFO")
    
    def take_snapshot(self) -> Tuple[bool, str]:
        """Сделать снимок"""
        self.add_log("Запрос на создание снимка", "INFO")
        
        with self.frame_lock:
            if self.current_frame is None:
                self.add_log("Нет текущего кадра для снимка", "ERROR")
                return False, "Нет видео"
            
            frame = self.current_frame.copy()
            self.add_log(f"Кадр получен, размер: {frame.shape}", "INFO")
        
        try:
            # Используем абсолютный путь без русских символов
            import os
            snapshot_dir = os.path.abspath(self.snapshots_path)
            self.add_log(f"Папка для снимков: {snapshot_dir}", "INFO")
            
            # Создаем папку если не существует
            if not os.path.exists(snapshot_dir):
                self.add_log(f"Создаем папку: {snapshot_dir}", "INFO")
                os.makedirs(snapshot_dir, exist_ok=True)
            
            # Проверяем права на запись
            if not os.access(snapshot_dir, os.W_OK):
                self.add_log(f"Нет прав на запись в папку: {snapshot_dir}", "ERROR")
                return False, f"Нет прав на запись в {snapshot_dir}"
            
            # Создаем имя файла только с латинскими символами
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(snapshot_dir, f"snapshot_{timestamp}.jpg")
            
            self.add_log(f"Сохраняем снимок: {filename}", "INFO")
            
            # Пробуем сохранить через cv2.imencode + обычное сохранение файла
            success = False
            error_msg = ""
            
            # Способ 1: cv2.imencode + обычное сохранение
            try:
                ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
                if ret:
                    with open(filename, 'wb') as f:
                        f.write(buffer.tobytes())
                    success = True
                    self.add_log("Снимок сохранен через imencode", "INFO")
                else:
                    error_msg = "cv2.imencode вернул False"
            except Exception as e:
                error_msg = f"Ошибка при imencode: {e}"
                self.add_log(error_msg, "ERROR")
            
            # Способ 2: через PIL если первый не сработал
            if not success:
                try:
                    from PIL import Image
                    # Конвертируем BGR в RGB
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    img = Image.fromarray(frame_rgb)
                    img.save(filename, 'JPEG', quality=95)
                    success = True
                    self.add_log("Снимок сохранен через PIL", "INFO")
                except Exception as e:
                    error_msg = f"Ошибка при сохранении через PIL: {e}"
                    self.add_log(error_msg, "ERROR")
            
            # Способ 3: cv2.imwrite с явным указанием пути в байтах
            if not success:
                try:
                    # Пробуем использовать путь в байтах
                    filename_bytes = filename.encode('utf-8')
                    ret = cv2.imwrite(filename_bytes, frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
                    if ret:
                        success = True
                        self.add_log("Снимок сохранен через imwrite с байтовым путем", "INFO")
                    else:
                        error_msg = "cv2.imwrite вернул False"
                except Exception as e:
                    error_msg = f"Ошибка при imwrite: {e}"
                    self.add_log(error_msg, "ERROR")
            
            if success:
                # Проверяем, что файл создан
                if os.path.exists(filename) and os.path.getsize(filename) > 0:
                    file_size = os.path.getsize(filename)
                    self.add_log(f"✅ Снимок успешно сохранен: {filename} (размер: {file_size} байт)", "INFO")
                    return True, filename
                else:
                    self.add_log(f"❌ Файл не создан или пустой", "ERROR")
                    return False, "Файл не создан"
            else:
                return False, error_msg
                
        except Exception as e:
            self.add_log(f"❌ Ошибка создания снимка: {e}", "ERROR")
            import traceback
            self.add_log(traceback.format_exc(), "ERROR")
            return False, str(e)
    
    def get_frame(self) -> Optional[np.ndarray]:
        """Получить текущий кадр"""
        with self.frame_lock:
            if self.current_frame is not None:
                return self.current_frame.copy()
        return None
    
    def get_status(self) -> Dict[str, Any]:
        """Получить статус камеры"""
        remaining_time = 0
        if self.recording and self.recording_start_time:
            elapsed = (datetime.now() - self.recording_start_time).total_seconds()
            remaining_time = max(0, self.recording_duration - elapsed)
        
        return {
            "connected": self.cap is not None and self.cap.isOpened() and self.is_streaming,
            "streaming": self.is_streaming,
            "recording": self.recording,
            "recording_remaining": remaining_time,
            "width": self.width,
            "height": self.height,
            "fps": round(self.current_fps, 1),
            "camera_url": self.camera_url,
            "record_path": self.record_path,
            "snapshots_path": self.snapshots_path,
            "codec": self.codec,
            "recording_duration": self.recording_duration
        }
    
    def update_settings(self, settings: Dict[str, Any]) -> None:
        """Обновить настройки"""
        was_connected = self.cap is not None and self.cap.isOpened()
        
        if "camera_url" in settings:
            self.camera_url = settings["camera_url"]
        if "username" in settings:
            self.username = settings["username"]
        if "password" in settings:
            self.password = settings["password"]
        if "record_path" in settings:
            self.record_path = settings["record_path"]
            os.makedirs(self.record_path, exist_ok=True)
        if "snapshots_path" in settings:
            self.snapshots_path = settings["snapshots_path"]
            os.makedirs(self.snapshots_path, exist_ok=True)
        if "codec" in settings:
            self.codec = settings["codec"]
        if "recording_duration" in settings:
            self.recording_duration = settings["recording_duration"]
        
        if was_connected:
            self.add_log("Настройки изменены, переподключаемся...", "INFO")
            self.disconnect()
            time.sleep(1)
            self.connect()
    
    def add_log(self, message: str, level: str = "INFO") -> None:
        """Добавить сообщение в лог"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = {
            "timestamp": timestamp,
            "level": level,
            "message": message
        }
        self.logs.append(log_entry)
        
        if len(self.logs) > 1000:
            self.logs = self.logs[-500:]
        
        #print(f"[{timestamp}] {level}: {message}")
    
    def get_logs(self, limit: int = 100) -> list:
        """Получить последние логи"""
        return self.logs[-limit:]


# Глобальный экземпляр сервиса камеры
camera_service = CameraService()
