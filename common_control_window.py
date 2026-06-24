import sys
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QHBoxLayout, QLabel
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

# Устанавливаем кодировку для всего приложения
if sys.platform == 'win32':
    # Для Windows
    import locale
    locale.setlocale(locale.LC_ALL, 'ru_RU.UTF-8')

class CommonControlWindow(QMainWindow):
    def __init__(self, config, data_provider):
        super().__init__()
        self.config = config
        self.data_provider = data_provider
        
        self.setWindowTitle("Контроль общего состояния")
        self.setGeometry(200, 200, 1100, 400)
        
        self.init_ui()
        self.init_timer()
    
    def _decode_text(self, text):
        """Декодирование текста для правильного отображения русских букв"""
        if isinstance(text, bytes):
            try:
                return text.decode('utf-8')
            except UnicodeDecodeError:
                try:
                    return text.decode('cp1251')
                except UnicodeDecodeError:
                    return text.decode('latin-1', errors='replace')
        elif isinstance(text, str):
            return text
        else:
            return str(text)
    
    def init_ui(self):
        """Инициализация интерфейса"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Устанавливаем шрифт, поддерживающий кириллицу
        font = QFont("Arial", 10)
        font.setStyleStrategy(QFont.PreferDefault)
        self.setFont(font)
        
        # Заголовок
        offline_mod = int(self.config.get('DEFAULT', "offline_mod"))

        if offline_mod:
            title_text = self._decode_text("Состояние датчиков системы (Включен offline режим)")
        else:
            title_text = self._decode_text("Состояние датчиков системы")
        
        title_label = QLabel(title_text)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # Таблица датчиков
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        
        # Декодируем заголовки столбцов
        headers = [
            self._decode_text("Датчик"),
            self._decode_text("Состояние (протокол)"),
            self._decode_text("Адрес (ip:port)"),
            self._decode_text("Сообщение")
        ]
        self.table.setHorizontalHeaderLabels(headers)
        
        # Настройки таблицы
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        layout.addWidget(self.table)
        
        # Кнопки управления
        button_layout = QHBoxLayout()
        
        self.refresh_btn = QPushButton(self._decode_text("Обновить сейчас"))
        self.refresh_btn.clicked.connect(self.update_sensors_data)
        
        self.close_btn = QPushButton(self._decode_text("Закрыть"))
        self.close_btn.clicked.connect(self.close)
        
        button_layout.addWidget(self.refresh_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.close_btn)
        
        layout.addLayout(button_layout)
        
        self.init_sensors_table()
    
    def init_timer(self):
        """Инициализация таймера для автообновления"""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_sensors_data)
        self.timer.start(1000)
    
    def init_sensors_table(self):
        """Инициализация таблицы датчиков из конфига"""
        sensors = [self._decode_text(s) for s in self.config.sections() if s != 'DEFAULT']
        self.table.setRowCount(len(sensors))
        
        for row, sensor_name in enumerate(sensors):
            original_sensor_name = sensor_name
            # Название датчика
            name_item = QTableWidgetItem(sensor_name)
            name_item.setData(Qt.UserRole, original_sensor_name)
            
            # Состояние и протокол
            enabled = self.config.get(original_sensor_name, 'ENABLED', fallback='0')
            protocol = self.config.get(original_sensor_name, 'PROTOCOL', fallback='?')
            
            # Декодируем текст состояния
            enabled_text = self._decode_text("ВКЛ") if enabled in ('1', 'true', 'True') else self._decode_text("ВЫКЛ")
            state_text = f"{enabled_text}"
            state_item = QTableWidgetItem(state_text)
            state_item.setTextAlignment(Qt.AlignCenter)
            
            # Адрес (ip:port из конфига)
            ip = self.config.get(original_sensor_name, 'IP', fallback='?')
            port = self.config.get(original_sensor_name, 'PORT', fallback='?')
            address_item = QTableWidgetItem(f"{ip}:{port}")
            address_item.setTextAlignment(Qt.AlignCenter)
            
            # Сообщение (пока пусто)
            message_item = QTableWidgetItem("--")
            
            # Добавляем элементы в таблицу
            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, state_item)
            self.table.setItem(row, 2, address_item)
            self.table.setItem(row, 3, message_item)
    
    def update_sensors_data(self):
        """Обновление данных в таблице"""
        current_data = self.data_provider.get_current_data()
        
        for row in range(self.table.rowCount()):
            sensor_name = self.table.item(row, 0).data(Qt.UserRole)
            
            # Обновляем только сообщение!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
            sensor_data = current_data.get(sensor_name, {})
            if sensor_data:
                message = self._decode_text(str(sensor_data))
            else:
                message = self._decode_text("Нет данных")
            self.table.item(row, 3).setText(message)
    
    def closeEvent(self, event):
        """Остановка таймера при закрытии окна"""
        self.timer.stop()
        event.accept()
