"""Вспомогательные расчёты ветра для bridge и веб-интерфейса."""
from __future__ import annotations

import math
from typing import Any, Dict

KNOT_TO_MPS = 0.5144


def _to_float(value: Any, default: float = 0.0) -> float:
    try:
        if value in (None, ''):
            return default
        return float(value)
    except Exception:
        return default


def normalize_angle(angle_deg: float) -> float:
    """Нормализует угол в диапазон [0, 360)."""
    value = _to_float(angle_deg)
    return value % 360.0


def _round_angle(angle_deg: float, digits: int = 1) -> float:
    """Округляет угол и не допускает отображения 360.0 вместо 0.0."""
    value = round(normalize_angle(angle_deg), digits)
    return 0.0 if value >= 360.0 else value



def calculate_stats_wind(data):
    """Вычисляет сектор направлений ветра и среднее направление.

    Возвращает словарь:
    - left: левая граница минимального охватывающего сектора;
    - right: правая граница минимального охватывающего сектора;
    - mean: среднее направление по круговой статистике.

    Алгоритм корректно работает при переходе через 0°/360°:
    например, для [350, 10] сектор будет 350° -> 10°, а не 10° -> 350°.
    """
    if not data:
        return None

    angles = []
    for value in data:
        try:
            if value in (None, '', '—', 'Н.Д'):
                continue
            angle = float(value)
        except Exception:
            continue
        if not math.isfinite(angle):
            continue
        angles.append(normalize_angle(angle))

    if not angles:
        return None

    # Удаляем дубликаты, сохраняя порядок (для Python 3.7+).
    unique_data = list(dict.fromkeys(angles))

    # Если после удаления дубликатов осталось одно значение.
    if len(unique_data) == 1:
        angle = _round_angle(unique_data[0], 1)
        return {
            'left': angle,
            'right': angle,
            'mean': angle,
            'width': 0.0,
        }

    # 1. Находим все возможные диапазоны.
    sorted_angles = sorted(unique_data)
    n = len(sorted_angles)

    ranges = []
    for i in range(n):
        start = sorted_angles[i]
        end = sorted_angles[(i + n - 1) % n]  # предыдущий в отсортированном списке
        if end < start:
            end += 360.0  # корректируем переход через 0°
        ranges.append((start, end, end - start))

    # 2. Выбираем диапазон с минимальной шириной.
    left, right, width = min(ranges, key=lambda x: x[2])
    if right > 360.0:
        right -= 360.0

    # 3. Рассчитываем среднее именно внутри выбранного сектора.
    #
    # Обычная круговая средняя через sin/cos хорошо работает для компактных
    # групп направлений, но при широком секторе и переходе через 0° она может
    # визуально «перепрыгнуть» на противоположную сторону розы. Для отметки
    # среднего на секторе важно, чтобы она всегда лежала в той же закрашенной
    # дуге left -> right. Поэтому разворачиваем все углы в координаты
    # выбранного минимального сектора и усредняем уже их.
    right_unwrapped = left + width
    unwrapped_angles = []
    for angle in angles:
        value = angle
        while value < left - 1e-9:
            value += 360.0
        while value > right_unwrapped + 1e-9:
            value -= 360.0
        if value < left - 1e-9:
            value += 360.0
        unwrapped_angles.append(value)

    avg_degrees = normalize_angle(sum(unwrapped_angles) / len(unwrapped_angles))

    return {
        'left': _round_angle(left, 1),
        'right': _round_angle(right, 1),
        'mean': _round_angle(avg_degrees, 1),
        'width': round(width, 1),
    }

def choose_board_side_from_directions(
    left_direction_deg: Any,
    right_direction_deg: Any,
    fallback: str = 'R',
) -> str:
    """Выбирает рабочий борт по логике исходного кода пользователя.

    Если доступен только один датчик, выбирается соответствующий борт.
    Если оба доступны, берётся среднее направление с учётом перехода через 360°.
    """
    has_left = left_direction_deg not in (None, '')
    has_right = right_direction_deg not in (None, '')
    if has_left and not has_right:
        return 'L'
    if has_right and not has_left:
        return 'R'
    if not has_left and not has_right:
        return fallback

    left = normalize_angle(_to_float(left_direction_deg))
    right = normalize_angle(_to_float(right_direction_deg))
    average = (left + right) / 2.0
    delta = abs(left - right)
    if delta > 180.0:
        average += 180.0
    average = normalize_angle(average)

    if 5.0 <= average <= 175.0:
        return 'R'
    if 185.0 <= average <= 355.0:
        return 'L'
    return fallback


def choose_board_side(
    left_sensor: Dict[str, Any] | None,
    right_sensor: Dict[str, Any] | None,
    fallback: str = 'R',
) -> str:
    """Выбирает рабочий борт по словарям датчиков {direction, speed}."""
    left_direction = None if not isinstance(left_sensor, dict) else left_sensor.get('direction')
    right_direction = None if not isinstance(right_sensor, dict) else right_sensor.get('direction')
    return choose_board_side_from_directions(left_direction, right_direction, fallback=fallback)


def calculate_true_wind(
    ship_speed_knots: Any,
    apparent_wind_speed_mps: Any,
    apparent_wind_angle_deg: Any,
    ship_heading_deg: Any,
) -> Dict[str, float]:
    """Считает истинный ветер.

    Ожидается, что:
    - скорость судна приходит в узлах;
    - скорость ветра приходит в м/с;
    - apparent_wind_angle_deg — угол ОТКУДА дует кажущийся ветер
      относительно носа судна, по часовой стрелке;
    - ship_heading_deg — курс судна в абсолютных градусах.

    Возвращает абсолютное направление истинного ветра (angle) и его скорость.
    Для совместимости также возвращает ключ angel.
    """
    ship_speed_mps = _to_float(ship_speed_knots) * KNOT_TO_MPS
    apparent_speed = max(0.0, _to_float(apparent_wind_speed_mps))
    apparent_rel_from = normalize_angle(apparent_wind_angle_deg)
    ship_heading = normalize_angle(ship_heading_deg)

    # Вектор "куда дует" в системе судна: +X вперёд, +Y на правый борт.
    # apparent_rel_from = 0° -> ветер дует с носа, значит вектор направлен назад.
    app_toward_x = -apparent_speed * math.cos(math.radians(apparent_rel_from))
    app_toward_y = -apparent_speed * math.sin(math.radians(apparent_rel_from))

    # Истинный ветер = кажущийся + скорость судна в системе судна.
    true_toward_x = app_toward_x + ship_speed_mps
    true_toward_y = app_toward_y

    true_speed = math.hypot(true_toward_x, true_toward_y)
    if true_speed <= 1e-9:
        true_rel_from = 0.0
    else:
        true_from_x = -true_toward_x
        true_from_y = -true_toward_y
        true_rel_from = normalize_angle(math.degrees(math.atan2(true_from_y, true_from_x)))

    true_abs_from = normalize_angle(ship_heading + true_rel_from)
    result = {
        'speed': round(true_speed, 2),
        'angle': round(true_abs_from, 1),
        'angel': round(true_abs_from, 1),
        'relative_angle': round(true_rel_from, 1),
        'ship_speed_mps': round(ship_speed_mps, 3),
    }
    return result


def true_wind_calculate(speed_sheep: Any, speed_wind: Any, angel: Any, angel_sheep: Any) -> Dict[str, float]:
    """Совместимый wrapper c исходным именем функции пользователя."""
    return calculate_true_wind(speed_sheep, speed_wind, angel, angel_sheep)


def _calc_vector(speed: float, direction_deg: float) -> tuple[float, float]:
    rad = math.radians(normalize_angle(direction_deg))
    return speed * math.sin(rad), speed * math.cos(rad)


def build_wind_bridge_payload(
    left_sensor: Dict[str, Any] | None,
    right_sensor: Dict[str, Any] | None,
    ship_course_deg: Any,
    ship_speed_knots: Any,
    selected_side_override: str | None = None,
) -> Dict[str, Any]:
    """Готовит полезную нагрузку для bridge и веб-интерфейса."""
    left_sensor = left_sensor or {}
    right_sensor = right_sensor or {}

    left_direction = normalize_angle(left_sensor.get('direction', 0.0))
    right_direction = normalize_angle(right_sensor.get('direction', 0.0))
    left_speed = max(0.0, _to_float(left_sensor.get('speed', 0.0)))
    right_speed = max(0.0, _to_float(right_sensor.get('speed', 0.0)))
    ship_course = normalize_angle(ship_course_deg)
    ship_speed = _to_float(ship_speed_knots)

    selected_side = choose_board_side(left_sensor, right_sensor)
    if selected_side_override in ('L', 'R'):
        selected_side = selected_side_override
    selected_sensor = left_sensor if selected_side == 'L' else right_sensor
    if not selected_sensor:
        selected_sensor = left_sensor or right_sensor or {'direction': 0.0, 'speed': 0.0}
        if selected_sensor is left_sensor:
            selected_side = 'L'
        elif selected_sensor is right_sensor:
            selected_side = 'R'

    apparent = {
        'direction': round(normalize_angle(selected_sensor.get('direction', 0.0)), 1),
        'speed': round(max(0.0, _to_float(selected_sensor.get('speed', 0.0))), 1),
        'ship_angle': round(ship_course, 1),
        'selected_side': selected_side,
    }
    true_wind = calculate_true_wind(
        ship_speed_knots=ship_speed,
        apparent_wind_speed_mps=apparent['speed'],
        apparent_wind_angle_deg=apparent['direction'],
        ship_heading_deg=ship_course,
    )

    lx, ly = _calc_vector(left_speed, left_direction)
    rx, ry = _calc_vector(right_speed, right_direction)
    avg_x = (lx + rx) / 2.0
    avg_y = (ly + ry) / 2.0
    avg_z = max(-8.0, min(8.0, (right_speed - left_speed) * 0.35))

    return {
        'selected_side': selected_side,
        'apparent': apparent,
        'true': {
            'direction': true_wind['angle'],
            'speed': true_wind['speed'],
            'ship_angle': round(ship_course, 1),
            'relative_angle': true_wind['relative_angle'],
        },
        'boards': {
            'left': {
                'direction': round(left_direction, 1),
                'speed': round(left_speed, 1),
                'ship_angle': round(ship_course, 1),
            },
            'right': {
                'direction': round(right_direction, 1),
                'speed': round(right_speed, 1),
                'ship_angle': round(ship_course, 1),
            },
        },
        'vector3d': {
            'x': round(avg_x, 2),
            'y': round(avg_y, 2),
            'z': round(avg_z, 2),
        },
    }
