import socket
import threading
import time
import logging
import binascii

class SensorPoller:
    def __init__(self, config, data_provider):
        self.config = config
        self.data_provider = data_provider
        self.is_running = False
        self.threads = []
        self.lock = threading.Lock()
        self.data = {
            '192.168.2.51:4002': ['press', '1LDB213,1090.35HPA,1298.420QFE,1194.36QNH,10.5HPA*33'],
            '192.168.2.52:4001': ['visibility', 'VTF-11120-11091-11385-///-0000-000.0-12.0-1.25-00'],
            '192.168.2.52:4003': ['wind_nose', "$WIMWV,240.4,R,6.5,M,A*12'"],
            '192.168.2.52:4002': ['wind', "$WIMWV,283.4,R,12.5,M,A*12'"],
            '192.168.2.51:4003': ['gps', '$GNRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,*6A'],
            '192.168.2.51:4004': ['altitude', '2025-02-24 12:24:45 CYY 05 5 123 ///// 113 ///// 246 ///// L00 M00 H00 T00 00000000 8775'],
            '192.168.2.51:4001': ['temp', 'Addr:0003 HUM:13.36 T2:25.29']
        }
        self.flag = False
        self.poll_interval = 1

    def start(self):
        """Запуск опроса датчиков"""
        if self.is_running:
            return

        self.is_running = True
        
        for section in self.config.sections():
            offline_mod = int(self.config.get('DEFAULT', "offline_mod"))

            if not self.config.getboolean(section, "ENABLED"):
                continue
            
            poll_command = self.config.get(section, 'POLL_COMMAND', fallback=None)
            
            thread = threading.Thread(
                target=self._poll_sensor,
                args=(section, offline_mod, poll_command),
                daemon=False
            )
            self.threads.append(thread)
            thread.start()

    def stop(self):
        """Остановка опроса датчиков"""
        if not self.is_running:
            return

        self.is_running = False
        
        for thread in self.threads:
            thread.join(timeout=1)

    def _bytes_to_hex(self, data):
        """Преобразование байтов в hex-строку"""
        if not data:
            return ""
        try:
            # Пробуем преобразовать в hex
            return data.hex().upper()
        except:
            # Если не получается, возвращаем как есть
            return str(data)

    def _handle_data(self, sensor_name, data):
        """Обработка полученных данных - всегда преобразуем в читаемый вид"""
        if not data:
            return
        
        # Пробуем декодировать как UTF-8
        try:
            decoded = data.decode('utf-8').strip()
            # Проверяем, есть ли непечатаемые символы
            if all(ord(c) < 128 and (c.isprintable() or c.isspace()) for c in decoded):
                self.data_provider.update_sensor_data(sensor_name, decoded)
                print(f"{sensor_name}: Получен текст: {decoded[:50]}")
                return
        except:
            pass
        
        # Если не получилось или есть спецсимволы, преобразуем в hex
        hex_data = self._bytes_to_hex(data)
        self.data_provider.update_sensor_data(sensor_name, hex_data)
        print(f"{sensor_name}: Получен hex: {hex_data[:50]}")

    def _poll_sensor(self, sensor_name, offline_mod, poll_command=None):
        """Цикл опроса датчика"""
        protocol = self.config.get(sensor_name, "PROTOCOL").lower()
        ip = self.config.get(sensor_name, "IP")
        port = self.config.getint(sensor_name, "PORT")
        reconnect_delay = 3
        
        while self.is_running:
            try:
                if protocol == "tcp":
                    if poll_command:
                        self._handle_tcp_with_poll(sensor_name, ip, port, offline_mod, poll_command)
                    else:
                        self._handle_tcp_listen(sensor_name, ip, port, offline_mod)
                elif protocol == "udp":
                    if poll_command:
                        self._handle_udp_with_poll(sensor_name, ip, port, poll_command)
                    else:
                        self._handle_udp_listen(sensor_name, port)
                
                time.sleep(0.1)
                
            except Exception as e:
                logging.error(f"{sensor_name} ошибка: {str(e)}")
                time.sleep(reconnect_delay)

    def _handle_tcp_listen(self, sensor_name, ip, port, offline_mod):
        """Обработка TCP соединения для датчиков, которые сами отправляют данные"""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(5)
            try:
                sock.connect((ip, port))
                print(f"{sensor_name}: Подключен к {ip}:{port} (режим прослушивания)\n")
            except socket.timeout:
                print(f'{sensor_name}: Ошибка - таймаут подключения\n')
                return
            except ConnectionRefusedError:
                print(f'{sensor_name}: Ошибка - соединение отклонено\n')
                return
            
            while self.is_running:
                try:
                    data = sock.recv(1024)
                    if data:
                        self._handle_data(sensor_name, data)
                except socket.timeout:
                    if offline_mod:
                        self.flag = True
                    if self.flag:
                        key = str(ip) + ':' + str(port)
                        if key in self.data:
                            self.data_provider.update_sensor_data(
                                self.data[key][0],
                                self.data[key][1]
                            )
                    else:
                        continue
                except Exception as e:
                    print(f"{sensor_name}: Ошибка приема данных: {e}")
                    break

    def _handle_tcp_with_poll(self, sensor_name, ip, port, offline_mod, poll_command):
        """Обработка TCP соединения для датчиков, которые нужно опрашивать командой"""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(5)
            try:
                sock.connect((ip, port))
                print(f"{sensor_name}: Подключен к {ip}:{port} (режим опроса по команде)\n")
            except socket.timeout:
                print(f'{sensor_name}: Ошибка - таймаут подключения\n')
                return
            except ConnectionRefusedError:
                print(f'{sensor_name}: Ошибка - соединение отклонено\n')
                return
            
            while self.is_running:
                try:
                    # Отправляем команду опроса
                    # Проверяем, является ли команда hex-строкой
                    if all(c in '0123456789ABCDEFabcdef' for c in poll_command):
                        # Если команда в hex-формате, конвертируем в байты
                        command = bytes.fromhex(poll_command)
                        print(f"{sensor_name}: Отправлена hex-команда: {poll_command}")
                    else:
                        # Обычная текстовая команда
                        command = poll_command.encode('utf-8') + b'\n'
                        print(f"{sensor_name}: Отправлена текстовая команда: {poll_command}")
                    
                    sock.send(command)
                    
                    # Получаем ответ
                    data = sock.recv(1024)
                    if data:
                        self._handle_data(sensor_name, data)
                    
                    # Ждем перед следующим опросом
                    time.sleep(self.poll_interval)
                    
                except socket.timeout:
                    print(f"{sensor_name}: Таймаут ожидания ответа\n")
                    if offline_mod:
                        self.flag = True
                    if self.flag:
                        key = str(ip) + ':' + str(port)
                        if key in self.data:
                            self.data_provider.update_sensor_data(
                                self.data[key][0],
                                self.data[key][1]
                            )
                except Exception as e:
                    print(f"{sensor_name}: Ошибка при опросе: {e}")
                    break

    def _handle_udp_listen(self, sensor_name, port):
        """Обработка UDP соединения для датчиков, которые сами отправляют данные"""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(('0.0.0.0', port))
            sock.settimeout(1)
            print(f"{sensor_name}: Прослушивание UDP порта {port}")
            
            while self.is_running:
                try:
                    data, addr = sock.recvfrom(1024)
                    self._handle_data(sensor_name, data)
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"{sensor_name}: Ошибка приема UDP: {e}")
                    break

    def _handle_udp_with_poll(self, sensor_name, ip, port, poll_command):
        """Обработка UDP соединения для датчиков, которые нужно опрашивать командой"""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(2)
            print(f"{sensor_name}: UDP опрос {ip}:{port}")
            
            while self.is_running:
                try:
                    # Отправляем команду опроса
                    if all(c in '0123456789ABCDEFabcdef' for c in poll_command):
                        command = bytes.fromhex(poll_command)
                        print(f"{sensor_name}: Отправлена UDP hex-команда: {poll_command}")
                    else:
                        command = poll_command.encode('utf-8') + b'\n'
                        print(f"{sensor_name}: Отправлена UDP текстовая команда: {poll_command}")
                    
                    sock.sendto(command, (ip, port))
                    
                    # Получаем ответ
                    data, addr = sock.recvfrom(1024)
                    self._handle_data(sensor_name, data)
                    
                    # Ждем перед следующим опросом
                    time.sleep(self.poll_interval)
                    
                except socket.timeout:
                    print(f"{sensor_name}: Таймаут ожидания UDP ответа")
                except Exception as e:
                    print(f"{sensor_name}: Ошибка UDP опроса: {e}")
                    break

    def set_poll_interval(self, interval):
        """Установка интервала опроса для датчиков с командой"""
        self.poll_interval = interval
