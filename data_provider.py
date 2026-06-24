import threading
from datetime import datetime, timedelta
from collections import defaultdict

class DataProvider:
    def __init__(self, buffer_size=10, timeout_seconds=10):
        self.buffer_size = buffer_size
        self.timeout = timedelta(seconds=timeout_seconds)  # Таймаут по умолчанию 60 секунд
        self.sensor_data = defaultdict(dict)
        self.history = defaultdict(list)
        self.lock = threading.Lock()
        self.active = True

    def update_sensor_data(self, sensor_name, raw_data):
        """Обновление сырых данных"""
        if not self.active or not raw_data:
            return
            
        with self.lock:
            entry = {
                'raw': raw_data,
                'timestamp': datetime.now()
            }
            self.sensor_data[sensor_name] = entry
            self.history[sensor_name].append(entry)
            
            # Ограничение истории
            if len(self.history[sensor_name]) > self.buffer_size:
                self.history[sensor_name].pop(0)

    def get_current_data(self):
        """Получение текущих данных с проверкой таймаута"""
        current_time = datetime.now()
        result = {}
        
        with self.lock:
            for name, data in self.sensor_data.items():
                # Если данные устарели, возвращаем пустую строку
                if current_time - data['timestamp'] > self.timeout:
                    result[name] = ""
                else:
                    result[name] = data['raw']
                    
            return result

    def shutdown(self):
        """Корректное завершение работы"""
        self.active = False
