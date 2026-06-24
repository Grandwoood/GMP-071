"""Утилиты для работы с датой и временем"""
from datetime import datetime


def now_str() -> str:
    """Возвращает текущую дату и время в формате строки"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
