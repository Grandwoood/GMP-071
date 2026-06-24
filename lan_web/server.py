"""HTTP сервер встроенного веб-интерфейса."""
import json
import logging
import mimetypes
import threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote

from technical_logging import write_technical_log

from .settings import HOST, LAN_IP, HTTP_PORT, LOGS_DIR, VIDEO_DIR, SNAPSHOTS_DIR, RECORDING_DURATION, PRESSURE_TREND_LIMIT
from .models.state import initial_state, lock
from .services.logs import ensure_logs_dir, list_log_entries, read_log_content, safe_log_path
from .services.camera import camera_service
from .utils.file_utils import read_file_as_txt_bytes, build_logs_archive_bytes
from .utils.datetime_utils import now_str
from .web.templates import HTML_TEMPLATE


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


def create_handler(state):
    class Handler(BaseHTTPRequestHandler):
        def _json(self, payload, code=200):
            data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(data)

        def _html(self, html, code=200):
            data = html.encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _send_download(self, filename, content_bytes, content_type='application/octet-stream'):
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content_bytes)))
            self.send_header('Content-Disposition', f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(content_bytes)

        def do_GET(self):
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            if parsed.path == '/':
                html = HTML_TEMPLATE.replace('__PRESSURE_TREND_LIMIT__', str(PRESSURE_TREND_LIMIT))
                self._html(html)
                return
            if parsed.path == '/api/state':
                with lock:
                    self._json(state)
                return
            if parsed.path == '/api/server_info':
                self._json({
                    'host': HOST,
                    'port': HTTP_PORT,
                    'local_ip': LAN_IP,
                    'lan_url': f'http://{LAN_IP}:{HTTP_PORT}'
                })
                return
            if parsed.path == '/api/logs':
                try:
                    rel_dir = qs.get('dir', [''])[0]
                    self._json(list_log_entries(unquote(rel_dir)))
                except Exception as exc:
                    self._json({'error': str(exc)}, 500)
                return
            if parsed.path == '/api/logs/read':
                try:
                    rel_path = qs.get('file', [''])[0]
                    limit_raw = qs.get('limit', ['300000'])[0]
                    if not rel_path:
                        self._json({'error': 'Файл не указан'}, 400)
                        return
                    try:
                        limit = int(limit_raw)
                    except Exception:
                        limit = 300000
                    self._json(read_log_content(unquote(rel_path), max_bytes=limit))
                except FileNotFoundError:
                    self._json({'error': 'Файл не найден'}, 404)
                    return
                except ValueError as exc:
                    self._json({'error': str(exc)}, 400)
                    return
                except Exception as exc:
                    self._json({'error': str(exc)}, 500)
                    return
            if parsed.path == '/api/logs/download':
                try:
                    rel_path = qs.get('file', [''])[0]
                    file_format = qs.get('format', ['original'])[0].lower()
                    if not rel_path:
                        self._json({'error': 'Файл не указан'}, 400)
                        return
                    path = safe_log_path(unquote(rel_path))
                    if file_format == 'txt':
                        content = read_file_as_txt_bytes(path)
                        self._send_download(f'{path.stem}.txt', content, 'text/plain; charset=utf-8')
                        return
                    content = path.read_bytes()
                    ctype = mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
                    self._send_download(path.name, content, ctype)
                    return
                except FileNotFoundError:
                    self._json({'error': 'Файл не найден'}, 404)
                    return
                except ValueError as exc:
                    self._json({'error': str(exc)}, 400)
                    return
                except Exception as exc:
                    self._json({'error': str(exc)}, 500)
                    return
            if parsed.path == '/api/logs/archive':
                try:
                    archive_name = f"logs_{now_str().replace(' ', '_').replace(':', '')}.zip"
                    self._send_download(archive_name, build_logs_archive_bytes(LOGS_DIR), 'application/zip')
                except Exception as exc:
                    self._json({'error': str(exc)}, 500)
                return
            if parsed.path == '/api/camera/stream':
                self.send_response(200)
                self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=frame')
                self.end_headers()
                try:
                    import time
                    if camera_service.cv2 is None:
                        return
                    while True:
                        frame = camera_service.get_frame()
                        if frame is not None:
                            ret, buffer = camera_service.cv2.imencode('.jpg', frame, [camera_service.cv2.IMWRITE_JPEG_QUALITY, 80])
                            if ret:
                                self.wfile.write(b'--frame\r\n')
                                self.wfile.write(b'Content-Type: image/jpeg\r\n\r\n')
                                self.wfile.write(buffer.tobytes())
                                self.wfile.write(b'\r\n')
                        time.sleep(0.05)
                except (BrokenPipeError, ConnectionResetError):
                    pass
                return
            if parsed.path == '/api/camera/status':
                self._json(camera_service.get_status())
                return
            if parsed.path == '/api/camera/logs':
                self._json(camera_service.get_logs(limit=50))
                return
            if parsed.path == '/api/camera/check_folders':
                import os
                try:
                    self._json({
                        'video_dir': str(VIDEO_DIR),
                        'video_exists': VIDEO_DIR.exists(),
                        'video_writable': os.access(str(VIDEO_DIR), os.W_OK) if VIDEO_DIR.exists() else False,
                        'snapshots_dir': str(SNAPSHOTS_DIR),
                        'snapshots_exists': SNAPSHOTS_DIR.exists(),
                        'snapshots_writable': os.access(str(SNAPSHOTS_DIR), os.W_OK) if SNAPSHOTS_DIR.exists() else False,
                        'videos_list': [f.name for f in VIDEO_DIR.glob('*.mp4')] if VIDEO_DIR.exists() else [],
                        'snapshots_list': [f.name for f in SNAPSHOTS_DIR.glob('*.jpg')] if SNAPSHOTS_DIR.exists() else [],
                    })
                except Exception as exc:
                    self._json({'error': str(exc)}, 500)
                return
            if parsed.path == '/api/camera/recordings':
                import os
                try:
                    recordings = []
                    if os.path.exists(VIDEO_DIR):
                        for file in sorted(os.listdir(VIDEO_DIR), reverse=True):
                            if file.endswith('.mp4'):
                                file_path = os.path.join(VIDEO_DIR, file)
                                stat = os.stat(file_path)
                                recordings.append({'filename': file, 'size': stat.st_size, 'created': now_str()})
                    self._json(recordings)
                except Exception as exc:
                    self._json({'error': str(exc)}, 500)
                return
            if parsed.path == '/api/camera/recording/download':
                try:
                    filename = qs.get('file', [''])[0]
                    if not filename:
                        self._json({'error': 'Файл не указан'}, 400)
                        return
                    file_path = VIDEO_DIR / filename
                    if not file_path.exists():
                        self._json({'error': 'Файл не найден'}, 404)
                        return
                    self._send_download(filename, file_path.read_bytes(), 'video/mp4')
                except Exception as exc:
                    self._json({'error': str(exc)}, 500)
                return
            if parsed.path == '/api/camera/snapshot/download':
                try:
                    filename = qs.get('file', [''])[0]
                    if not filename:
                        self._json({'error': 'Файл не указан'}, 400)
                        return
                    file_path = SNAPSHOTS_DIR / filename
                    if not file_path.exists():
                        self._json({'error': 'Файл не найден'}, 404)
                        return
                    self._send_download(filename, file_path.read_bytes(), 'image/jpeg')
                except Exception as exc:
                    self._json({'error': str(exc)}, 500)
                return
            self._json({'error': 'Not found', 'path': parsed.path}, 404)

        def do_POST(self):
            parsed = urlparse(self.path)
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length) if content_length > 0 else b'{}'
            try:
                data = json.loads(post_data.decode('utf-8')) if post_data else {}
            except Exception:
                data = {}
            if parsed.path == '/api/client-log':
                level = str(data.get('level', 'info')).lower()
                message = str(data.get('message', '')).strip()
                source = str(data.get('source', 'web')).strip() or 'web'
                if not message:
                    self._json({'success': True})
                    return
                if len(message) > 4000:
                    message = message[:4000] + ' ...[truncated]'
                level_name = {
                    'debug': 'DEBUG',
                    'info': 'INFO',
                    'warning': 'WARNING',
                    'warn': 'WARNING',
                    'error': 'ERROR',
                    'critical': 'CRITICAL',
                }.get(level, 'INFO')
                write_technical_log(level_name, f'technical.client.{source}', message)
                self._json({'success': True})
                return
            if parsed.path == '/api/camera/connect':
                success, message = camera_service.connect()
                self._json({'success': success, 'message': message})
                return
            if parsed.path == '/api/camera/disconnect':
                self._json({'success': True, 'message': camera_service.disconnect()})
                return
            if parsed.path == '/api/camera/recording/start':
                duration = data.get('duration', camera_service.recording_duration)
                success, filename = camera_service.start_recording(duration)
                self._json({'success': success, 'filename': filename if success else None, 'message': filename if not success else f'Запись начата: {filename}'})
                return
            if parsed.path == '/api/camera/recording/stop':
                success, filename = camera_service.stop_recording()
                self._json({'success': success, 'filename': filename if success else None, 'message': filename if success else None})
                return
            if parsed.path == '/api/camera/recording/toggle':
                if camera_service.recording:
                    success, filename = camera_service.stop_recording()
                    self._json({'success': success, 'message': filename if success else None, 'recording': False, 'filename': filename})
                else:
                    duration = data.get('duration', camera_service.recording_duration)
                    success, filename = camera_service.start_recording(duration)
                    self._json({'success': success, 'message': filename if success else None, 'recording': success, 'filename': filename})
                return
            if parsed.path == '/api/camera/recording/duration':
                duration = data.get('duration', RECORDING_DURATION)
                camera_service.set_recording_duration(duration)
                self._json({'success': True, 'duration': duration})
                return
            if parsed.path == '/api/camera/snapshot':
                success, filename = camera_service.take_snapshot()
                self._json({'success': success, 'filename': filename if success else None, 'message': filename if not success else None})
                return
            if parsed.path == '/api/camera/settings':
                camera_service.update_settings(data)
                success = camera_service.save_config()
                self._json({'success': success, 'message': 'Настройки сохранены' if success else 'Ошибка сохранения'})
                return
            if parsed.path == '/api/camera/test':
                try:
                    if camera_service.cv2 is None:
                        self._json({'success': False, 'message': 'OpenCV не установлен'})
                        return
                    url = data.get('url', '')
                    username = data.get('username', '')
                    password = data.get('password', '')
                    if username and password and '://' in url:
                        protocol, rest = url.split('://', 1)
                        test_url = f'{protocol}://{username}:{password}@{rest}'
                    else:
                        test_url = url
                    cap = camera_service.cv2.VideoCapture()
                    cap.set(camera_service.cv2.CAP_PROP_BUFFERSIZE, 2)
                    if cap.open(test_url):
                        ret, _ = cap.read()
                        cap.release()
                        if ret:
                            self._json({'success': True, 'message': 'Подключение успешно!'})
                            return
                    self._json({'success': False, 'message': 'Не удалось получить видеопоток'})
                except Exception as exc:
                    self._json({'success': False, 'message': str(exc)})
                return
            if parsed.path == '/api/camera/autoconnect':
                success, url = camera_service.test_multiple_urls()
                if success:
                    camera_service.camera_url = url
                    camera_service.save_config()
                    self._json({'success': True, 'url': url})
                else:
                    self._json({'success': False, 'message': url})
                return
            self._json({'error': 'Not found', 'path': parsed.path}, 404)

        def log_message(self, format, *args):
            pass

    return Handler


def print_access_info(host=None, port=None):
    host = host or HOST
    port = port or HTTP_PORT
    print('Веб-интерфейс доступен:')
    print(f'  Локально:  http://127.0.0.1:{port}')
    print(f'  По сети:   http://{LAN_IP}:{port}')
    print('Если Windows спросит про брандмауэр, разрешите доступ для частной сети.\n')

def create_server(state=None, host=None, port=None):
    ensure_logs_dir()
    state = state or initial_state
    host = host or HOST
    port = port or HTTP_PORT
    return ReusableThreadingHTTPServer((host, port), create_handler(state))


def start_server_in_thread(state=None, host=None, port=None):
    server = create_server(state=state, host=host, port=port)
    thread = threading.Thread(target=server.serve_forever, name='lan-web-server', daemon=True)
    thread.start()
    return server, thread


def serve_forever(state=None, host=None, port=None):
    server = create_server(state=state, host=host, port=port)
    try:
        print_access_info(host=host, port=port)
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            camera_service.disconnect()
        except Exception:
            pass
        server.shutdown()
        server.server_close()
