from PyQt5 import QtCore, QtGui
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFormLayout, QGroupBox, QTabWidget, QFrame, QGridLayout,
    QAction, QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QColor, QPalette

import pyqtgraph as pg
import numpy as np
from datetime import datetime
from common_control_window import CommonControlWindow
from sensor_parser import SensorParser
import gc
import time
from collections import deque
import psutil
import os


PLOT_BG_COLOR = '#f0f0f0'  # Цвет фона графиков

# Настройка стиля PyQtGraph
pg.setConfigOption('background', PLOT_BG_COLOR)
pg.setConfigOption('foreground', 'k')
pg.setConfigOptions(antialias=True)

class StatusIndicator(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(30, 30)
        self.setMaximumSize(30, 30)
        self.set_status(True)
        self.setStyleSheet("border-radius: 15px;")
    
    def set_status(self, ok):
        palette = self.palette()
        color = QColor(0, 255, 0) if ok else QColor(255, 0, 0)
        palette.setColor(QPalette.Background, color)
        self.setAutoFillBackground(True)
        self.setPalette(palette)
        self.setFrameStyle(QFrame.Panel | QFrame.Sunken)


class WindDiagramWidget(QWidget):
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.title_label = QLabel(title)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.title_label)

        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setAspectLocked(True)
        self.plot_widget.setBackground(PLOT_BG_COLOR)
        self.plot_widget.hideAxis('left')
        self.plot_widget.hideAxis('bottom')
        self.layout.addWidget(self.plot_widget)

        self.polar_plot = self.plot_widget.getPlotItem()
        self.polar_plot.setRange(xRange=[-1.2, 1.2], yRange=[-1.2, 1.2])

        # Кэшируем все графические элементы
        self.circles = []
        self.radii_lines = []
        self.angle_labels = []
        self.wind_sectors = []  # [sector1, sector2]
        self.ship_indicator_item = None
        self.wind_line = None
        self.center_text1 = None
        self.center_text2 = None
        self.center_circle = None

        self.current_data = {
            'speed': 0,
            'direction': 0,
            'ship_angle': None,
            'min_angle1': 0,
            'max_angle1': 0,
            'min_angle2': 0,
            'max_angle2': 0
        }

        self._init_graphics()

    def _init_graphics(self):
        """Создаём все графические элементы один раз"""
        # Сетка: круги
        for r in np.linspace(0.2, 1.0, 5):
            circle = pg.QtWidgets.QGraphicsEllipseItem(-r, -r, r*2, r*2)
            circle.setPen(pg.mkPen(color='gray', width=0.5))
            self.plot_widget.addItem(circle)
            self.circles.append(circle)

        # Радиальные линии
        for angle in np.arange(0, 360, 10):
            rad = np.radians(angle)
            x = np.sin(rad)
            y = np.cos(rad)
            line = pg.PlotDataItem([0, x], [0, y], pen=pg.mkPen(color='gray', width=0.5))
            self.plot_widget.addItem(line)
            self.radii_lines.append(line)

            if angle % 30 == 0:
                text = pg.TextItem(str(angle), anchor=(0.5, 0.5))
                text.setPos(1.1 * x, 1.1 * y)
                self.plot_widget.addItem(text)
                self.angle_labels.append(text)

        # Центральный круг
        self.center_circle = pg.QtWidgets.QGraphicsEllipseItem(-0.6, -0.6, 1.2, 1.2)
        self.center_circle.setBrush(pg.mkBrush('white'))
        self.center_circle.setPen(pg.mkPen(color='gray', width=1))
        self.plot_widget.addItem(self.center_circle)

        # Секторы (создаём пустые)
        self.wind_sectors = [None, None]  # два сектора

        # Ветер (линия)
        self.wind_line = pg.PlotDataItem(pen=pg.mkPen(color='#24388a', width=2))
        self.plot_widget.addItem(self.wind_line)

        # Текст
        self.center_text1 = pg.TextItem("", anchor=(0.5, 0.5))
        self.center_text1.setColor('black')
        self.plot_widget.addItem(self.center_text1)

        self.center_text2 = pg.TextItem("", anchor=(0.5, 0.5))
        self.center_text2.setColor('black')
        self.plot_widget.addItem(self.center_text2)

        # Корабль
        self.ship_indicator_item = pg.PlotDataItem(pen=pg.mkPen(color='black', width=1))
        self.plot_widget.addItem(self.ship_indicator_item)

    def update_diagram(self, speed, direction, ship_angle=None):
        """Обновляем круговую диаграмму ветра"""
        try:
            # Сохраняем текущие данные
            self.current_data.update({
                'speed': speed,
                'direction': direction,
                'ship_angle': ship_angle,
                'min_angle1': direction - 15,
                'max_angle1': direction + 15,
                'min_angle2': direction - 30,
                'max_angle2': direction + 30
            })
            
            # Вызываем отрисовку
            self.redraw_diagram()
        except Exception as e:
            print(f"Ошибка обновления диаграммы: {e}")

    def redraw_diagram(self):
        """Обновляем только данные, не создавая новых объектов"""
        data = self.current_data
        direction = data['direction'] % 360

        # --- Обновляем секторы ---
        for i, (min_a, max_a, r_min, r_max) in enumerate([
            ((direction - 15) % 360, (direction + 15) % 360, 0.8, 1.0),
            ((direction - 30) % 360, (direction + 30) % 360, 0.6, 0.8)
        ]):
            # Удаляем старый сектор
            if self.wind_sectors[i] is not None:
                self.plot_widget.removeItem(self.wind_sectors[i])
                self.wind_sectors[i] = None

            # Создаём новый полигон
            angles = self._linspace_angles(min_a, max_a)
            rads = np.radians(angles)
            x_outer = r_max * np.sin(rads)
            y_outer = r_max * np.cos(rads)
            x_inner = r_min * np.sin(rads)
            y_inner = r_min * np.cos(rads)

            points = []
            for x, y in zip(x_outer, y_outer):
                points.append(QtCore.QPointF(x, y))
            for x, y in zip(reversed(x_inner), reversed(y_inner)):
                points.append(QtCore.QPointF(x, y))

            polygon = QtGui.QPolygonF(points)
            sector = pg.QtWidgets.QGraphicsPolygonItem(polygon)
            sector.setBrush(pg.mkBrush(0, 0, 255, 50 if i == 0 else 100))
            sector.setPen(pg.mkPen(None))
            sector.setZValue(10)
            self.plot_widget.addItem(sector)
            self.wind_sectors[i] = sector

        # --- Обновляем линию ветра ---
        angle_rad = np.radians(direction)
        x = 0.75 * np.sin(angle_rad)
        y = 0.75 * np.cos(angle_rad)
        self.wind_line.setData([0, x], [0, y])

        # --- Обновляем текст ---
        self.center_text1.setText(f"{direction:.0f}°")
        self.center_text1.setPos(0, 0)
        self.center_text2.setText(f"{data['speed']:.1f} м/с")
        self.center_text2.setPos(0, -0.2)

        # --- Корабль ---
        if data['ship_angle'] is not None:
            ship_angle = data['ship_angle'] % 360
            self._update_ship_indicator(ship_angle)
        else:
            if self.ship_indicator_item:
                self.ship_indicator_item.setData([], [])

    def draw_wind_sector(self, min_angle, max_angle, r_min, r_max, color, alpha):
        """Рисует сектор ветра"""
        if min_angle > max_angle:
            angles1 = np.linspace(min_angle, 360, 50)
            angles2 = np.linspace(0, max_angle, 50)
            angles = np.concatenate((angles1, angles2))
        else:
            angles = np.linspace(min_angle, max_angle, 100)

        rads = np.radians(angles)
        x_inner = r_min * np.sin(rads)
        y_inner = r_min * np.cos(rads)
        x_outer = r_max * np.sin(rads)
        y_outer = r_max * np.cos(rads)

        points = []
        for x, y in zip(x_outer, y_outer):
            points.append(QtCore.QPointF(x, y))
        for x, y in zip(reversed(x_inner), reversed(y_inner)):
            points.append(QtCore.QPointF(x, y))

        polygon = QtGui.QPolygonF(points)
        sector = pg.QtWidgets.QGraphicsPolygonItem(polygon)

        sector.setBrush(pg.mkBrush(0, 0, 255, alpha))
        sector.setPen(pg.mkPen(None))

        sector.setZValue(10)

        self.plot_widget.addItem(sector)

    def draw_ship_indicator(self, ship_angle):
        """Рисует индикатор направления корабля"""
        ship_points = np.array([
            [0, 0.525], [-0.08, -0.075], [-0.05, -0.525], [0.05, -0.525], [0.08, -0.075], [0, 0.525]
        ])

        # Поворачиваем точки согласно углу корабля
        angle_rad = np.radians(-ship_angle + 90)
        rot_matrix = np.array([
            [np.cos(angle_rad), -np.sin(angle_rad)],
            [np.sin(angle_rad), np.cos(angle_rad)]
        ])

        rotated_points = np.dot(ship_points, rot_matrix)
        x = rotated_points[:, 0]
        y = rotated_points[:, 1]

        ship = pg.PlotDataItem(x, y, pen=pg.mkPen(color='black', width=1))
        self.plot_widget.addItem(ship)

    def _linspace_angles(self, min_angle, max_angle):
        """Обработка углов, пересекающих 0°"""
        if min_angle > max_angle:
            angles1 = np.linspace(min_angle, 360, 50)
            angles2 = np.linspace(0, max_angle, 50)
            return np.concatenate((angles1, angles2))
        return np.linspace(min_angle, max_angle, 100)

    def _update_ship_indicator(self, ship_angle):
        """Обновляем индикатор корабля"""
        ship_points = np.array([
            [0, 0.525], [-0.08, -0.075], [-0.05, -0.525], [0.05, -0.525], [0.08, -0.075], [0, 0.525]
        ])
        angle_rad = np.radians(-ship_angle + 90)
        rot_matrix = np.array([
            [np.cos(angle_rad), -np.sin(angle_rad)],
            [np.sin(angle_rad), np.cos(angle_rad)]
        ])
        rotated = np.dot(ship_points, rot_matrix)
        self.ship_indicator_item.setData(rotated[:, 0], rotated[:, 1])


class WindTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QHBoxLayout(self)
        
        # Создаем две диаграммы - кажущийся и истинный ветер
        self.apparent_wind = WindDiagramWidget("Кажущийся ветер")
        self.true_wind = WindDiagramWidget("Истинный ветер")
        
        self.layout.addWidget(self.apparent_wind)
        self.layout.addWidget(self.true_wind)

    def update_diagrams(self, apparent_speed, apparent_dir, true_speed, true_dir, ship_angle):
        """Обновляем обе диаграммы"""
        self.apparent_wind.update_diagram(apparent_speed, apparent_dir, ship_angle)
        self.true_wind.update_diagram(true_speed, true_dir, ship_angle)


class WeatherApp(QMainWindow):
    def __init__(self, config, data_provider, sensor_poller):
        super().__init__()
        self.config = config
        self.data_provider = data_provider
        self.sensor_poller = sensor_poller
        self.sensor_status_items = {}
        self.external_status_items = {}
        self.external_systems = [
            'Аппаратура приема факсимильной и телеграфной информации (ИСЗ, FAX, RTTY)',
            'Волнение от буёв',
            'Данные о массовой концентрации аэрозольных частиц "Борей"',
            'Данные о температурном профиле атмосферы'
        ]
        self.external_system_keywords = {
            self.external_systems[0]: ['исз', 'fax', 'rtty', 'факс', 'телеграф'],
            self.external_systems[1]: ['буй', 'буёв', 'буев', 'волнение'],
            self.external_systems[2]: ['борей', 'аэрозоль', 'аэрозольных'],
            self.external_systems[3]: ['температурный профиль', 'профиль атмосферы', 'атмосферы']
        }

        self.init_ui()
        self.init_timers()

    def _decode_text(self, text):
        """Безопасное приведение текста к строке для корректного отображения кириллицы."""
        if isinstance(text, bytes):
            for encoding in ('utf-8', 'cp1251', 'cp866', 'latin-1'):
                try:
                    return text.decode(encoding)
                except UnicodeDecodeError:
                    continue
            return text.decode('latin-1', errors='replace')
        return str(text)

    def init_ui(self):
        """Главное окно: вкладки состояния датчиков и сторонних систем."""
        self.setWindowTitle("Метеостанция")
        self.setGeometry(100, 100, 1000, 600)

        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        self.tabs = QTabWidget(self)
        layout.addWidget(self.tabs)

        # Вкладка 1: датчики из config.ini
        sensors_tab = QWidget(self)
        sensors_layout = QVBoxLayout(sensors_tab)
        sensors_layout.setContentsMargins(10, 10, 10, 10)
        sensors_layout.setSpacing(8)

        try:
            offline_mod = self.config.getint('DEFAULT', 'offline_mod', fallback=0)
        except Exception:
            offline_mod = 0

        title_text = "Состояние датчиков системы"
        #if offline_mod:
            #title_text += " (Включен offline режим)"

        title_label = QLabel(self._decode_text(title_text))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        sensors_layout.addWidget(title_label)

        self.sensor_table = QTableWidget(self)
        self.sensor_table.setColumnCount(4)
        self.sensor_table.setHorizontalHeaderLabels([
            self._decode_text("№"),
            self._decode_text("Датчик"),
            self._decode_text("Настройки (IP:PORT)"),
            self._decode_text("Состояние")
        ])
        self.sensor_table.verticalHeader().setVisible(False)
        self.sensor_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.sensor_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.sensor_table.setAlternatingRowColors(True)
        self.sensor_table.setShowGrid(True)

        header = self.sensor_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)

        sensors_layout.addWidget(self.sensor_table)
        self.tabs.addTab(sensors_tab, self._decode_text("Датчики системы"))

        # Вкладка 2: состояние сторонних систем
        external_tab = QWidget(self)
        external_layout = QVBoxLayout(external_tab)
        external_layout.setContentsMargins(10, 10, 10, 10)
        external_layout.setSpacing(8)

        external_title = QLabel(self._decode_text("Состояние сторонних систем"))
        external_title.setAlignment(Qt.AlignCenter)
        external_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        external_layout.addWidget(external_title)

        self.external_table = QTableWidget(self)
        self.external_table.setColumnCount(3)
        self.external_table.setHorizontalHeaderLabels([
            self._decode_text("Номер датчика"),
            self._decode_text("Название датчика"),
            self._decode_text("Состояние")
        ])
        self.external_table.verticalHeader().setVisible(False)
        self.external_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.external_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.external_table.setAlternatingRowColors(True)
        self.external_table.setShowGrid(True)

        external_header = self.external_table.horizontalHeader()
        external_header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        external_header.setSectionResizeMode(1, QHeaderView.Stretch)
        external_header.setSectionResizeMode(2, QHeaderView.ResizeToContents)

        external_layout.addWidget(self.external_table)
        self.tabs.addTab(external_tab, self._decode_text("Сторонние системы"))

        self.init_main_sensor_table()
        self.init_external_systems_table()
        self.create_menu()

    def _enabled_text(self, sensor_name):
        enabled = self.config.get(sensor_name, 'ENABLED', fallback='0')
        return str(enabled).strip().lower() in ('1', 'true', 'yes', 'on', 'вкл')

    def _sensor_address(self, sensor_name):
        ip = self.config.get(sensor_name, 'IP', fallback='?')
        port = self.config.get(sensor_name, 'PORT', fallback='?')
        return f"{ip}:{port}"

    def init_main_sensor_table(self):
        """Первичное заполнение таблицы датчиками из config.ini."""
        sensors = [s for s in self.config.sections() if s != 'DEFAULT']
        self.sensor_status_items.clear()
        self.sensor_table.setRowCount(len(sensors))

        for row, sensor_name in enumerate(sensors):
            shown_name = self._decode_text(sensor_name)

            number_item = QTableWidgetItem(str(row + 1))
            number_item.setTextAlignment(Qt.AlignCenter)

            sensor_item = QTableWidgetItem(shown_name)
            sensor_item.setData(Qt.UserRole, sensor_name)

            settings_item = QTableWidgetItem(self._sensor_address(sensor_name))
            settings_item.setTextAlignment(Qt.AlignCenter)

            status_item = QTableWidgetItem("●")
            status_item.setTextAlignment(Qt.AlignCenter)
            font = status_item.font()
            font.setPointSize(18)
            font.setBold(True)
            status_item.setFont(font)
            status_item.setData(Qt.UserRole, sensor_name)

            self.sensor_table.setItem(row, 0, number_item)
            self.sensor_table.setItem(row, 1, sensor_item)
            self.sensor_table.setItem(row, 2, settings_item)
            self.sensor_table.setItem(row, 3, status_item)
            self.sensor_status_items[sensor_name] = status_item

        self.update_main_sensor_table()

    def init_external_systems_table(self):
        """Первичное заполнение таблицы состояния сторонних систем."""
        self.external_status_items.clear()
        self.external_table.setRowCount(len(self.external_systems))

        for row, system_name in enumerate(self.external_systems):
            number_item = QTableWidgetItem(str(row + 1))
            number_item.setTextAlignment(Qt.AlignCenter)

            name_item = QTableWidgetItem(self._decode_text(system_name))
            name_item.setData(Qt.UserRole, system_name)

            status_item = QTableWidgetItem("●")
            status_item.setTextAlignment(Qt.AlignCenter)
            font = status_item.font()
            font.setPointSize(18)
            font.setBold(True)
            status_item.setFont(font)
            status_item.setData(Qt.UserRole, system_name)

            self.external_table.setItem(row, 0, number_item)
            self.external_table.setItem(row, 1, name_item)
            self.external_table.setItem(row, 2, status_item)
            self.external_status_items[system_name] = status_item

        self.update_external_systems_table()

    def _external_system_has_current_data(self, system_name, current_data):
        """Проверяет наличие актуальных данных по названию или ключевым словам сторонней системы."""
        if current_data.get(system_name):
            return True

        keywords = self.external_system_keywords.get(system_name, [])
        if not keywords:
            return False

        for data_name, value in current_data.items():
            if not value:
                continue

            data_name_text = self._decode_text(data_name).lower()
            value_text = self._decode_text(value).lower()

            for keyword in keywords:
                keyword_text = self._decode_text(keyword).lower()
                if keyword_text in data_name_text or keyword_text in value_text:
                    return True

        return False

    def update_external_systems_table(self):
        """Обновляет зелёные/красные круги в таблице сторонних систем."""
        if not hasattr(self, 'external_table'):
            return

        try:
            current_data = self.data_provider.get_current_data()
        except Exception:
            current_data = {}

        for row in range(self.external_table.rowCount()):
            name_item = self.external_table.item(row, 1)
            status_item = self.external_table.item(row, 2)
            if name_item is None or status_item is None:
                continue

            system_name = name_item.data(Qt.UserRole) or name_item.text()
            has_data = self._external_system_has_current_data(system_name, current_data)
            if has_data:
                self._set_status_item(status_item, True, "Данные от сторонней системы получаем")
            else:
                self._set_status_item(status_item, False, "Данные от сторонней системы не приходят")

    def _set_status_item(self, status_item, ok, tooltip):
        """Окрашивает круг состояния: зелёный — данные есть, красный — данных нет."""
        status_item.setText("●")
        color = QColor(0, 160, 0) if ok else QColor(210, 0, 0)
        status_item.setForeground(QtGui.QBrush(color))
        status_item.setToolTip(self._decode_text(tooltip))

    def _sensor_has_current_data(self, sensor_name, current_data):
        """Проверяет наличие актуальных данных по имени датчика или offline-псевдониму."""
        if current_data.get(sensor_name):
            return True

        # В offline-режиме часть тестовых данных в SensorPoller записывается
        # во внутренние имена вроде press/gps/wind. Сопоставляем их по IP:PORT.
        try:
            key = self._sensor_address(sensor_name)
            poller_data = getattr(self.sensor_poller, 'data', {})
            alias = poller_data.get(key, [None])[0]
            if alias and current_data.get(alias):
                return True
        except Exception:
            pass

        return False

    def update_main_sensor_table(self):
        """Обновляет зелёные/красные круги в таблице главного окна."""
        if not hasattr(self, 'sensor_table'):
            return

        try:
            current_data = self.data_provider.get_current_data()
        except Exception:
            current_data = {}

        for row in range(self.sensor_table.rowCount()):
            sensor_item = self.sensor_table.item(row, 1)
            status_item = self.sensor_table.item(row, 3)
            if sensor_item is None or status_item is None:
                continue

            sensor_name = sensor_item.data(Qt.UserRole) or sensor_item.text()
            if not self._enabled_text(sensor_name):
                self._set_status_item(status_item, False, "Датчик выключен в config.ini")
                continue

            has_data = self._sensor_has_current_data(sensor_name, current_data)
            if has_data:
                self._set_status_item(status_item, True, "Данные получаем от датчика")
            else:
                self._set_status_item(status_item, False, "Данные от датчика не приходят")

    def init_timers(self):
        """Запускает опрос датчиков и автообновление таблицы."""
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_ui)
        self.update_timer.start(1000)

        try:
            self.sensor_poller.start()
        except Exception as e:
            print(f"Ошибка запуска опроса датчиков: {e}")

    def create_menu(self):
        """Меню главного окна без раздела «Помощь» и без пункта КН-01с."""
        menubar = self.menuBar()
        menubar.clear()

        mode_menu = menubar.addMenu('Режим')

        common_action = QAction('Контроль общий', self)
        common_action.triggered.connect(self.show_common_control)
        mode_menu.addAction(common_action)

        exit_action = QAction('Выход', self)
        exit_action.triggered.connect(self.close)
        menubar.addAction(exit_action)

    def show_common_control(self):
        """Открывает окно «Контроль общего состояния»."""
        try:
            if not hasattr(self, 'common_control_window'):
                self.common_control_window = CommonControlWindow(self.config, self.data_provider)
                self.common_control_window.destroyed.connect(
                    lambda: hasattr(self, 'common_control_window') and delattr(self, 'common_control_window')
                )

            self.common_control_window.show()
            self.common_control_window.raise_()
        except Exception as e:
            error_msg = f"Не удалось открыть окно контроля: {str(e)}"
            print(error_msg)
            QMessageBox.critical(self, "Ошибка", error_msg)

    def update_ui(self):
        """Периодическое обновление главного окна."""
        try:
            self.update_main_sensor_table()
            self.update_external_systems_table()
        except Exception as e:
            print(f"Ошибка при обновлении UI: {str(e)}")

    def closeEvent(self, event):
        """Корректное закрытие программы."""
        try:
            self.update_timer.stop()
        except Exception:
            pass
        try:
            self.sensor_poller.stop()
        except Exception:
            pass
        try:
            self.data_provider.shutdown()
        except Exception:
            pass
        event.accept()

