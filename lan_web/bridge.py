"""Мост между датчиками проекта и встроенным веб-интерфейсом."""
from __future__ import annotations

import json
import logging
import math
import random
import struct
import threading
import time
from copy import deepcopy
from datetime import datetime
from typing import Any, Dict

from sensor_parser import SensorParser
from technical_logging import write_technical_log
from .models.state import initial_state, lock, push_history
from .settings import PRESSURE_TREND_LIMIT, WIND_SECTOR_HISTORY_LIMIT, WIND_SECTOR_2MIN_HISTORY_LIMIT
from .wind_tools import build_wind_bridge_payload, calculate_stats_wind


DATAFLOW_LOGGER = logging.getLogger("technical.dataflow")


def _json_for_log(payload: Any) -> str:
    """Компактно сериализует отладочную информацию для технического .log."""
    try:
        return json.dumps(payload, ensure_ascii=False, default=str, separators=(",", ":"))
    except Exception:
        return repr(payload)


def _log_dataflow_error(tag: str, payload: Dict[str, Any]) -> None:
    """Пишет ERROR-строку прямо в технический лог, не влияя на работу программы."""
    try:
        write_technical_log(
            'ERROR',
            'technical.dataflow',
            f"ERROR {tag} | {_json_for_log(payload)}",
        )
    except Exception:
        pass


def _log_dataflow_info(tag: str, payload: Dict[str, Any]) -> None:
    """Обратная совместимость: диагностические payload теперь пишем как ERROR."""
    _log_dataflow_error(tag, payload)


def _history_snapshot(values: Any, tail: int = 30) -> Dict[str, Any]:
    if not isinstance(values, list):
        return {"count": 0, "tail": []}
    return {"count": len(values), "tail": values[-tail:]}


BUOY_FIELDS = [
    'collection_time',
    'longitude',
    'latitude',
    'wave_direction',
    'voltage',
    'temperature',
    'swell_wave_period',
    'swell_wave_height',
    'mean_wave_period',
    'mean_wave_height',
    'max_wave_period',
    'max_wave_height',
    'one_tenth_wave_period',
    'one_tenth_wave_height',
    'one_third_wave_period',
    'one_third_wave_height',
    'autonomy_time_hours',
]


def _to_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or value == '':
            return default
        return float(value)
    except Exception:
        return default


def _to_optional_float(value: Any) -> float | None:
    """Возвращает число или None, не подменяя отсутствующие данные нулём."""
    if value in (None, '', '—', 'Н.Д'):
        return None
    try:
        number = float(value)
    except Exception:
        return None
    if not math.isfinite(number):
        return None
    return number


def _safe_get(mapping: Dict[str, Any], key: str, default: Any = None) -> Any:
    return mapping.get(key, default) if isinstance(mapping, dict) else default


def _normalize_name(value: Any) -> str:
    return str(value or '').casefold().replace(' ', '')


def _find_sensor_entry(parsed_data: Dict[str, Dict[str, Any]], *aliases: str) -> tuple[str, Dict[str, Any]]:
    """Возвращает имя датчика и словарь данных по точному или частичному совпадению."""
    if not parsed_data:
        return '', {}

    normalized_map = {_normalize_name(name): (name, data) for name, data in parsed_data.items()}

    for alias in aliases:
        alias_norm = _normalize_name(alias)
        if not alias_norm:
            continue
        if alias_norm in normalized_map:
            return normalized_map[alias_norm]
        for key_norm, item in normalized_map.items():
            if alias_norm in key_norm:
                return item
    return '', {}


def _find_sensor(parsed_data: Dict[str, Dict[str, Any]], *aliases: str) -> Dict[str, Any]:
    """Возвращает первый словарь данных по точному или частичному совпадению имени датчика."""
    return _find_sensor_entry(parsed_data, *aliases)[1]




def _config_enabled_sections(config) -> list[str]:
    """Возвращает список включённых датчиков из config.ini."""
    if config is None:
        return []
    sensors: list[str] = []
    try:
        sections = list(config.sections())
    except Exception:
        return []
    for section in sections:
        try:
            enabled = config.getboolean(section, 'ENABLED', fallback=False)
        except Exception:
            enabled = False
        if enabled:
            sensors.append(section)
    return sensors


def _find_sensor_name_by_alias(sensor_names: list[str], current_data: Dict[str, str], *aliases: str) -> str:
    """Ищет имя датчика среди ожидаемых секций, затем среди текущих данных."""
    candidates = list(sensor_names or [])
    for name in current_data.keys():
        if name not in candidates:
            candidates.append(name)

    normalized = [(_normalize_name(name), name) for name in candidates]
    for alias in aliases:
        alias_norm = _normalize_name(alias)
        if not alias_norm:
            continue
        for name_norm, name in normalized:
            if name_norm == alias_norm:
                return name
        for name_norm, name in normalized:
            if alias_norm in name_norm:
                return name
    return ''


def _sensor_has_line(current_data: Dict[str, str], sensor_name: str) -> bool:
    """True, если от датчика сейчас есть непустая строка."""
    if not sensor_name:
        return False
    value = current_data.get(sensor_name)
    return value is not None and str(value).strip() != ''


def _sensor_label(sensor_name: str, fallback: str) -> str:
    return sensor_name or fallback


def _build_status_algorithm(
    config,
    current_data: Dict[str, str],
    previous_selected_side: str = 'R',
) -> Dict[str, Any]:
    """Считает цвет статуса и при необходимости принудительно выбирает борт.

    Правила:
    - все включённые датчики из config.ini прислали строки -> зелёный;
    - нет одного датчика из пары ДСНВАЦ-8 или ДТВЦ-4 -> жёлтый и выбор
      противоположного борта;
    - если одиночные отказы парных датчиков требуют разные рабочие борта
      (например ДСНВАЦ-8(л.б.) + ДТВЦ-4(пр.б.)) -> красный;
    - нет обоих датчиков любой пары или нет любого другого включённого
      датчика -> красный.
    """
    current_data = current_data or {}
    expected = _config_enabled_sections(config)

    # Если список датчиков недоступен, используем только факт наличия текущих строк.
    if not expected:
        has_any = any(str(value).strip() for value in current_data.values())
        return {
            'level': 'green' if has_any else 'red',
            'label': 'Все датчики: данные есть' if has_any else 'Нет строк от датчиков',
            'selected_board_override': None,
            'available_sensors': [name for name, value in current_data.items() if str(value).strip()],
            'missing_sensors': [],
            'details': [],
        }

    wind_left_name = _find_sensor_name_by_alias(expected, current_data, 'ДСНВАЦ-8(л.б.)')
    wind_right_name = _find_sensor_name_by_alias(expected, current_data, 'ДСНВАЦ-8(пр.б.)')
    temp_left_name = _find_sensor_name_by_alias(expected, current_data, 'ДТВЦ-4(л.б.)')
    temp_right_name = _find_sensor_name_by_alias(expected, current_data, 'ДТВЦ-4(пр.б.)')

    paired_names = {name for name in (wind_left_name, wind_right_name, temp_left_name, temp_right_name) if name}
    missing_all = [name for name in expected if not _sensor_has_line(current_data, name)]
    other_missing = [name for name in missing_all if name not in paired_names]

    red_reasons: list[str] = []
    yellow_reasons: list[str] = []
    board_candidates: list[tuple[int, str, str]] = []

    wind_left_has = _sensor_has_line(current_data, wind_left_name)
    wind_right_has = _sensor_has_line(current_data, wind_right_name)
    temp_left_has = _sensor_has_line(current_data, temp_left_name)
    temp_right_has = _sensor_has_line(current_data, temp_right_name)

    def add_pair_result(
        priority: int,
        pair_key: str,
        left_name: str,
        right_name: str,
        left_fallback: str,
        right_fallback: str,
        left_has: bool,
        right_has: bool,
    ) -> None:
        """Добавляет результат проверки пары левого/правого борта."""
        if not (left_name and right_name):
            return

        left_label = _sensor_label(left_name, left_fallback)
        right_label = _sensor_label(right_name, right_fallback)

        if not left_has and not right_has:
            red_reasons.append(f"нет данных от пары {left_label} / {right_label}")
        elif not left_has:
            yellow_reasons.append(f"нет данных от {left_label}, выбран правый борт")
            board_candidates.append((priority, 'R', f'{pair_key}_left_missing'))
        elif not right_has:
            yellow_reasons.append(f"нет данных от {right_label}, выбран левый борт")
            board_candidates.append((priority, 'L', f'{pair_key}_right_missing'))

    add_pair_result(
        1,
        'wind',
        wind_left_name,
        wind_right_name,
        'ДСНВАЦ-8(л.б.)',
        'ДСНВАЦ-8(пр.б.)',
        wind_left_has,
        wind_right_has,
    )
    add_pair_result(
        2,
        'temperature',
        temp_left_name,
        temp_right_name,
        'ДТВЦ-4(л.б.)',
        'ДТВЦ-4(пр.б.)',
        temp_left_has,
        temp_right_has,
    )

    if other_missing:
        shown = ', '.join(other_missing[:6])
        if len(other_missing) > 6:
            shown += f" и ещё {len(other_missing) - 6}"
        red_reasons.append(f"нет данных от других датчиков: {shown}")

    selected_board_override = None
    if board_candidates:
        board_candidates.sort(key=lambda item: item[0], reverse=True)
        candidate_sides = {side for _, side, _ in board_candidates}
        if len(candidate_sides) > 1:
            red_reasons.append(
                'конфликт выбора борта между парными датчиками: '
                'один отказ требует левый борт, другой — правый борт'
            )
            selected_board_override = None
        else:
            selected_board_override = board_candidates[0][1]
    elif previous_selected_side in ('L', 'R'):
        selected_board_override = None

    if red_reasons:
        level = 'red'
        label = 'Ошибка датчиков: ' + '; '.join(red_reasons[:3])
    elif yellow_reasons:
        level = 'yellow'
        label = 'Предупреждение: ' + '; '.join(yellow_reasons[:3])
    else:
        level = 'green'
        label = 'Все датчики: данные есть'

    return {
        'level': level,
        'label': label,
        'selected_board_override': selected_board_override,
        'available_sensors': [name for name in expected if _sensor_has_line(current_data, name)],
        'missing_sensors': missing_all,
        'details': {
            'wind_pair': {
                'left': {'name': wind_left_name, 'has_data': wind_left_has},
                'right': {'name': wind_right_name, 'has_data': wind_right_has},
            },
            'temperature_pair': {
                'left': {'name': temp_left_name, 'has_data': temp_left_has},
                'right': {'name': temp_right_name, 'has_data': temp_right_has},
            },
            'other_missing': other_missing,
            'board_candidates': board_candidates,
        },
    }

def _pick_board_value(left: Dict[str, Any], right: Dict[str, Any], key: str, side: str, default: float = 0.0) -> float:
    primary = left if side == 'L' else right
    secondary = right if side == 'L' else left
    if isinstance(primary, dict) and primary.get(key) not in (None, ''):
        return _to_float(primary.get(key), default)
    if isinstance(secondary, dict) and secondary.get(key) not in (None, ''):
        return _to_float(secondary.get(key), default)
    return default


def _average_defined(*values: Any, default: float = 0.0, digits: int = 1) -> float:
    nums = [float(v) for v in values if v not in (None, '')]
    if not nums:
        return round(default, digits)
    return round(sum(nums) / len(nums), digits)


def _radiation_value(parsed_data: Dict[str, Dict[str, Any]], *aliases: str) -> float:
    data = _find_sensor(parsed_data, *aliases)
    return round(_to_float(_safe_get(data, 'radiation_w_m2')), 1)


def _reset_buoy_wave_fields(state: Dict[str, Any]) -> None:
    buoy = state.setdefault('buoy', {})
    for field in BUOY_FIELDS:
        buoy[field] = 'Н.Д'


def _apply_buoy_wave_payload(state: Dict[str, Any], payload: Dict[str, Any] | None) -> bool:
    buoy = state.setdefault('buoy', {})
    if not isinstance(payload, dict) or not any(payload.get(field) not in (None, '') for field in BUOY_FIELDS):
        _reset_buoy_wave_fields(state)
        return False

    for field in BUOY_FIELDS:
        value = payload.get(field)
        buoy[field] = value if value not in (None, '') else 'Н.Д'

    mean_height = payload.get('mean_wave_height') or payload.get('swell_wave_height') or payload.get('max_wave_height')
    temperature = payload.get('temperature')
    voltage = payload.get('voltage')

    if mean_height not in (None, ''):
        buoy['wave_height'] = round(_to_float(mean_height), 2)
    if temperature not in (None, ''):
        buoy['water_temp'] = round(_to_float(temperature), 1)
    if voltage not in (None, ''):
        # Старое поле battery оставлено для вкладки гидрометрического комплекса.
        # Если пришло напряжение, показываем его как число без изменения новой вкладки.
        buoy['battery'] = round(_to_float(voltage), 2)

    buoy['status'] = 'ONLINE'
    buoy['note'] = 'Данные получены от волномерного буя.'
    return True


def _find_buoy_payload(parsed_data: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    return _find_sensor(parsed_data, 'волномер', 'буй', 'буи', 'buoy', 'wave buoy', 'wavebuoy')


def _decode_float32_hex_be(hex_value: Any) -> float | None:
    if not hex_value:
        return None
    try:
        value = float(struct.unpack('>f', bytes.fromhex(str(hex_value)))[0])
    except Exception:
        return None
    if not math.isfinite(value):
        return None
    return value


def _decode_rainfall_intensity_mm_h(parsed_rain: Dict[str, Any]) -> float | None:
    if not parsed_rain:
        return None
    if parsed_rain.get('rainfall_mm') not in (None, ''):
        return round(_to_float(parsed_rain.get('rainfall_mm')), 2)
    value = _decode_float32_hex_be(parsed_rain.get('rainfall_hex'))
    return None if value is None else round(value, 2)


def _decode_rainfall_accumulated_mm(parsed_rain: Dict[str, Any]) -> float | None:
    if not parsed_rain:
        return None
    value = _decode_float32_hex_be(parsed_rain.get('rainfall_acc_hex'))
    return None if value is None else round(value, 2)



def _angle_or_none(value: Any) -> float | None:
    if value in (None, '', '—', 'Н.Д'):
        return None
    try:
        angle = float(value)
    except Exception:
        return None
    if not math.isfinite(angle):
        return None
    return angle % 360.0


def _update_wind_sector_histories(
    state: Dict[str, Any],
    limit: int = WIND_SECTOR_HISTORY_LIMIT,
    source_info: Dict[str, Any] | None = None,
    two_min_limit: int = WIND_SECTOR_2MIN_HISTORY_LIMIT,
) -> None:
    """Обновляет истории направлений ветра и записывает сектора в state.

    Центральная тёмно-синяя линия розы ветров должна показывать мгновенное
    направление из payload.direction. Для секторов считаются две отдельные
    истории:
    - direction_history / sector_10min / sector: внешний сектор за 10 минут;
    - direction_history_2min / sector_2min: внутренний сектор за 2 минуты.

    При опросе раз в секунду лимиты 600 и 120 точек соответствуют 10 и
    2 минутам. Дополнительно пишет ERROR-строку в технический лог, чтобы
    видеть, какие значения ушли на розы ветров.
    """
    wind = state.setdefault('wind', {})
    histories_10min = wind.setdefault('direction_history', {})
    histories_2min = wind.setdefault('direction_history_2min', {})

    targets = {
        'apparent': wind.get('apparent', {}),
        'true': wind.get('true', {}),
        'board_left': wind.get('boards', {}).get('left', {}),
        'board_right': wind.get('boards', {}).get('right', {}),
    }

    calculated_10min = {}
    calculated_2min = {}
    debug_targets = {}

    for name, payload in targets.items():
        if not isinstance(payload, dict):
            payload = {}

        history_10min = histories_10min.setdefault(name, [])
        history_2min = histories_2min.setdefault(name, [])

        raw_angle = payload.get('direction')
        angle = _angle_or_none(raw_angle)
        if angle is not None:
            push_history(history_10min, angle, limit)
            push_history(history_2min, angle, two_min_limit)

        calculated_10min[name] = calculate_stats_wind(history_10min)
        calculated_2min[name] = calculate_stats_wind(history_2min)

        debug_targets[name] = {
            'input_direction_instant': raw_angle,
            'input_speed': payload.get('speed'),
            'input_ship_angle': payload.get('ship_angle'),
            'normalized_instant_direction_added': angle,
            'history_10min': _history_snapshot(history_10min),
            'history_2min': _history_snapshot(history_2min),
            'sector_10min_external_light_blue': calculated_10min[name],
            'sector_2min_internal_gray': calculated_2min[name],
            'central_dark_blue_line_direction': angle if angle is not None else raw_angle,
        }

    def apply_sectors(payload: Dict[str, Any], key: str) -> None:
        if not isinstance(payload, dict):
            return
        instant = _angle_or_none(payload.get('direction'))
        sector_10min = calculated_10min.get(key)
        sector_2min = calculated_2min.get(key)
        # sector оставлен как совместимый алиас на 10-минутный внешний сектор.
        payload['sector'] = sector_10min
        payload['sector_10min'] = sector_10min
        payload['sector_2min'] = sector_2min
        payload['instant_direction'] = instant

    apply_sectors(wind.setdefault('apparent', {}), 'apparent')
    apply_sectors(wind.setdefault('selected_apparent', {}), 'apparent')
    apply_sectors(wind.setdefault('true', {}), 'true')
    apply_sectors(wind.setdefault('calculated_true', {}), 'true')
    apply_sectors(wind.setdefault('boards', {}).setdefault('left', {}), 'board_left')
    apply_sectors(wind.setdefault('boards', {}).setdefault('right', {}), 'board_right')

    _log_dataflow_info('wind_rose_backend_payload', {
        'where': 'lan_web.bridge._update_wind_sector_histories',
        'source': source_info or {},
        'limits': {
            'sector_10min_points': limit,
            'sector_2min_points': two_min_limit,
        },
        'meaning': {
            'dark_blue_line': 'instant value from *.direction',
            'light_blue_outer_sector': 'sector_10min / sector, calculated from 10-minute history',
            'gray_inner_sector': 'sector_2min, calculated from 2-minute history',
        },
        'selected_side': wind.get('selected_side'),
        'roses_passed_to_web': {
            'windSvgApparentMain': {
                'from': 'state.wind.apparent / state.wind.selected_apparent',
                'data': wind.get('apparent'),
            },
            'windSvgTrueMain': {
                'from': 'state.wind.true / state.wind.calculated_true',
                'data': wind.get('true'),
            },
            'windSvgSensor1': {
                'from': 'state.wind.boards.left',
                'data': wind.get('boards', {}).get('left'),
            },
            'windSvgSensor2': {
                'from': 'state.wind.boards.right',
                'data': wind.get('boards', {}).get('right'),
            },
        },
        'calculation': debug_targets,
    })

def _update_pressure_histories(
    state: Dict[str, Any],
    pressure_hpa: float,
    limit: int,
    sensor_trend: float | None = None,
    source_info: Dict[str, Any] | None = None,
) -> float:
    """Обновляет историю давления и барической тенденции.

    Если ДАДЦ-4 передал pressure_trend, используем именно это значение.
    Расчёт по истории оставлен только как резерв для offline mode или случаев,
    когда датчик не прислал тенденцию. Также в технический лог пишется
    ERROR-строка со всей цепочкой: источник -> значение -> история графика.
    """
    main = state.setdefault('main', {})
    pressure_history = main.setdefault('pressure_history_hpa', [])

    pressure_value = round(_to_float(pressure_hpa), 2)
    sensor_trend_value = _to_optional_float(sensor_trend)

    # Не засоряем историю стартовым нулём, когда ДАДЦ-4 ещё не пришёл.
    # Именно такой ноль раньше давал ложную тенденцию 1013.0 при первом
    # нормальном давлении: 1013.0 - 0.0.
    if pressure_value > 0:
        push_history(pressure_history, pressure_value, limit)

    if sensor_trend_value is not None:
        trend_value = round(sensor_trend_value, 2)
        trend_source = 'sensor_pressure_trend'
    else:
        valid_pressure_history = [
            float(value)
            for value in pressure_history
            if _to_optional_float(value) is not None and float(value) > 0
        ]
        if len(valid_pressure_history) >= 2:
            trend_value = round(valid_pressure_history[-1] - valid_pressure_history[0], 2)
            trend_source = 'calculated_from_valid_pressure_history'
        else:
            trend_value = round(_to_float(main.get('pressure_trend'), 0.0), 2)
            trend_source = 'fallback_previous_value_no_sensor_trend'

    trend_history = main.setdefault('pressure_trend_history', [])
    push_history(trend_history, trend_value, limit)
    wind_trend_history = state.setdefault('wind', {}).setdefault('pressure_trend_history', [])
    push_history(wind_trend_history, trend_value, limit)

    main['pressure_trend'] = trend_value
    main['pressure_trend_hpa_3h'] = trend_value

    _log_dataflow_info('pressure_trend_backend_payload', {
        'where': 'lan_web.bridge._update_pressure_histories',
        'source': source_info or {},
        'input': {
            'pressure_hpa_arg': pressure_hpa,
            'pressure_hpa_saved': pressure_value,
            'sensor_trend_raw': sensor_trend,
            'sensor_trend_parsed': sensor_trend_value,
        },
        'result': {
            'trend_source': trend_source,
            'trend_value': trend_value,
            'state_main_pressure_trend': main.get('pressure_trend'),
            'state_main_pressure_trend_hpa_3h': main.get('pressure_trend_hpa_3h'),
        },
        'graph_passed_to_web': {
            'svg_id': 'pressureTrendSvgMain',
            'from': 'state.main.pressure_trend_history',
            'values': trend_history,
            'count': len(trend_history),
            'fallback_from': 'state.wind.pressure_trend_history',
            'fallback_values': wind_trend_history,
            'fallback_count': len(wind_trend_history),
        },
        'pressure_history_hpa': {
            'from': 'state.main.pressure_history_hpa',
            'values': pressure_history,
            'count': len(pressure_history),
        },
        'limit': limit,
    })
    return trend_value

def _calc_dew_point(temp_c: float, humidity: float) -> float:
    if humidity <= 0:
        return 0.0
    a = 17.27
    b = 237.7
    gamma = (a * temp_c) / (b + temp_c) + math.log(max(humidity, 1e-6) / 100.0)
    return round((b * gamma) / (a - gamma), 1)


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _walk(prev: float, step: float, low: float, high: float, digits: int = 1) -> float:
    base = prev if isinstance(prev, (int, float)) else (low + high) / 2.0
    value = _clamp(base + random.uniform(-step, step), low, high)
    return round(value, digits)


def _walk_angle(prev: float, step: float = 12.0) -> float:
    base = prev if isinstance(prev, (int, float)) else random.uniform(0.0, 359.9)
    return round((base + random.uniform(-step, step)) % 360.0, 1)


def _is_offline_mode(config) -> bool:
    if config is None:
        return False
    try:
        value = str(config.get('DEFAULT', 'offline_mod', fallback='0')).strip().lower()
    except Exception:
        return False
    return value in {'1', 'true', 'yes', 'on'}


def _apply_offline_wave_buoy_data(
    state: Dict[str, Any],
    now: datetime,
    ship_angle: float,
    water_temp: float,
) -> None:
    """Заполняет вкладку «Волномерные буи» тестовыми данными в offline_mod."""
    buoy = state.setdefault('buoy', {})

    mean_wave_height = _walk(buoy.get('mean_wave_height', buoy.get('wave_height', 0.7)), 0.12, 0.0, 4.5, 2)
    swell_wave_height = _walk(buoy.get('swell_wave_height', max(0.0, mean_wave_height - 0.15)), 0.08, 0.0, 4.0, 2)
    max_wave_height = round(max(mean_wave_height, _walk(buoy.get('max_wave_height', mean_wave_height + 0.45), 0.14, 0.0, 7.0, 2)), 2)
    one_tenth_height = round(max(mean_wave_height, _walk(buoy.get('one_tenth_wave_height', mean_wave_height + 0.22), 0.10, 0.0, 6.0, 2)), 2)
    one_third_height = round(max(mean_wave_height, _walk(buoy.get('one_third_wave_height', mean_wave_height + 0.12), 0.09, 0.0, 5.5, 2)), 2)

    buoy.update({
        'status': 'ТЕСТ',
        'collection_time': now.strftime('%Y-%m-%d %H:%M:%S'),
        'longitude': state.get('gps', {}).get('lon', 'Н.Д'),
        'latitude': state.get('gps', {}).get('lat', 'Н.Д'),
        'wave_direction': _walk_angle(buoy.get('wave_direction', ship_angle), 9.0),
        'voltage': _walk(buoy.get('voltage', 12.2), 0.04, 9.0, 14.5, 2),
        'temperature': water_temp,
        'autonomy_time_hours': _walk(buoy.get('autonomy_time_hours', 72.0), 0.25, 0.0, 240.0, 1),
        'swell_wave_period': _walk(buoy.get('swell_wave_period', 7.5), 0.18, 2.0, 20.0, 1),
        'swell_wave_height': swell_wave_height,
        'mean_wave_period': _walk(buoy.get('mean_wave_period', 6.2), 0.15, 2.0, 18.0, 1),
        'mean_wave_height': mean_wave_height,
        'max_wave_period': _walk(buoy.get('max_wave_period', 8.8), 0.22, 2.0, 24.0, 1),
        'max_wave_height': max_wave_height,
        'one_tenth_wave_period': _walk(buoy.get('one_tenth_wave_period', 7.1), 0.18, 2.0, 22.0, 1),
        'one_tenth_wave_height': one_tenth_height,
        'one_third_wave_period': _walk(buoy.get('one_third_wave_period', 6.8), 0.18, 2.0, 22.0, 1),
        'one_third_wave_height': one_third_height,
        'wave_height': mean_wave_height,
        'water_temp': water_temp,
        'note': 'Тестовые данные волномерного буя для веб-интерфейса (offline_mod=1)',
    })
    buoy['battery'] = int(round(_clamp((_to_float(buoy.get('voltage'), 12.2) - 9.0) / 5.5 * 100.0, 0.0, 100.0)))


def _build_random_state(config, prev_state: Dict[str, Any]) -> Dict[str, Any]:
    state = deepcopy(prev_state)
    station_name = 'GMP-01'
    if config is not None:
        station_name = config.get('DEFAULT', 'station_name', fallback=station_name)

    now = datetime.now()
    prev_main = prev_state.get('main', {})
    prev_gps = prev_state.get('gps', {})
    prev_boards = prev_state.get('wind', {}).get('boards', {})
    prev_left = prev_boards.get('left', {})
    prev_right = prev_boards.get('right', {})

    temp_left = _walk(prev_main.get('temperature_left', prev_main.get('temperature_air', 16.5)), 0.7, -25.0, 38.0, 1)
    temp_right = _walk(prev_main.get('temperature_right', prev_main.get('temperature_air', 16.8)), 0.7, -25.0, 38.0, 1)
    humidity_left = _walk(prev_main.get('humidity_left', prev_main.get('humidity', 72.0)), 2.8, 25.0, 100.0, 1)
    humidity_right = _walk(prev_main.get('humidity_right', prev_main.get('humidity', 70.0)), 2.8, 25.0, 100.0, 1)
    dew_left = _calc_dew_point(temp_left, humidity_left)
    dew_right = _calc_dew_point(temp_right, humidity_right)

    visibility = int(_walk(prev_main.get('visibility_m', 8200), 450.0, 300.0, 10000.0, 0))
    pressure = _walk(prev_main.get('pressure_hpa', 1012.4), 0.45, 980.0, 1045.0, 2)
    qfe = round(pressure - random.uniform(0.8, 3.5), 3)
    qnh = round(pressure + random.uniform(0.2, 2.0), 2)
    cloud_1 = int(_walk(prev_main.get('cloud_base_1', 280), 25.0, 50.0, 900.0, 0))
    cloud_2 = int(_walk(prev_main.get('cloud_base_2', 560), 35.0, 120.0, 1400.0, 0))
    cloud_3 = int(_walk(prev_main.get('cloud_base_3', 980), 50.0, 250.0, 2200.0, 0))
    water_temp = _walk(prev_main.get('water_temperature', 12.8), 0.3, -2.0, 32.0, 1)
    rain_intensity = _walk(prev_main.get('rain_intensity_mm_h', 0.0), 0.25, 0.0, 25.0, 2)
    rain_acc = _walk(prev_main.get('rain_accumulated_mm', 2.2), 0.35, 0.0, 300.0, 2)

    ship_angle = _walk_angle(_to_float(prev_gps.get('course', 25.0)), 6.0)
    gps_speed = _walk(_to_float(prev_gps.get('speed', 6.4)), 0.35, 0.0, 18.0, 1)

    left_dir = _walk_angle(_to_float(prev_left.get('direction', ship_angle + 20.0)), 10.0)
    left_speed = _walk(_to_float(prev_left.get('speed', 7.2)), 0.9, 0.0, 32.0, 1)
    right_dir = _walk_angle(_to_float(prev_right.get('direction', ship_angle + 35.0)), 10.0)
    right_speed = _walk(_to_float(prev_right.get('speed', 8.0)), 0.9, 0.0, 32.0, 1)

    lat_value = 59.93 + random.uniform(-0.03, 0.03)
    lon_value = 30.31 + random.uniform(-0.03, 0.03)

    wind_payload = build_wind_bridge_payload(
        left_sensor={'direction': left_dir, 'speed': left_speed},
        right_sensor={'direction': right_dir, 'speed': right_speed},
        ship_course_deg=ship_angle,
        ship_speed_knots=gps_speed,
    )
    selected_side = wind_payload['selected_side']
    selected_temp = temp_left if selected_side == 'L' else temp_right
    selected_humidity = humidity_left if selected_side == 'L' else humidity_right
    selected_dew = dew_left if selected_side == 'L' else dew_right

    state['station'] = station_name
    state['updated_at'] = now.strftime('%Y-%m-%d %H:%M:%S')
    state['system_status'] = 'OFFLINE TEST'
    # Пока алгоритм проверки строк от всех датчиков не добавлен, индикатор статуса всегда зелёный.
    state['status_indicator'] = {'level': 'green', 'label': 'Все датчики: данные есть'}

    state['main']['selected_board'] = selected_side
    state['main']['temperature_left'] = temp_left
    state['main']['temperature_right'] = temp_right
    state['main']['humidity_left'] = humidity_left
    state['main']['humidity_right'] = humidity_right
    state['main']['dew_point_left'] = dew_left
    state['main']['dew_point_right'] = dew_right
    state['main']['temperature_air'] = selected_temp
    state['main']['humidity'] = selected_humidity
    state['main']['dew_point'] = selected_dew
    state['main']['visibility_m'] = visibility
    state['main']['pressure_hpa'] = pressure
    state['main']['qfe'] = qfe
    state['main']['qnh'] = qnh
    state['main']['cloud_base_1'] = cloud_1
    state['main']['cloud_base_2'] = cloud_2
    state['main']['cloud_base_3'] = cloud_3
    state['main']['water_temperature'] = water_temp
    state['main']['rain_snow'] = rain_intensity
    state['main']['rain_intensity_mm_h'] = rain_intensity
    state['main']['rain_accumulated_mm'] = rain_acc

    state['gps'] = {
        'station_name': station_name,
        'lat': f'{lat_value:.5f}',
        'lon': f'{lon_value:.5f}',
        'course': f'{ship_angle:.1f}',
        'speed': f'{gps_speed:.1f}',
        'date': now.strftime('%Y-%m-%d'),
        'time': now.strftime('%H:%M:%S'),
        'status': 'TEST',
    }

    state['wind']['apparent'] = dict(wind_payload['apparent'])
    state['wind']['true'] = dict(wind_payload['true'])
    state['wind']['calculated_true'] = dict(wind_payload['true'])
    state['wind']['selected_apparent'] = dict(wind_payload['apparent'])
    state['wind']['selected_side'] = selected_side
    state['wind']['boards'] = dict(wind_payload['boards'])
    state['wind']['vector3d'] = dict(wind_payload['vector3d'])
    state['wind']['vector3d']['z'] = round(
        max(-8.0, min(8.0, state['wind']['vector3d']['z'] + random.uniform(-0.5, 0.5))),
        2,
    )
    _update_wind_sector_histories(
        state,
        WIND_SECTOR_HISTORY_LIMIT,
        source_info={
            'mode': 'offline_mod',
            'left_sensor': 'offline generated left board',
            'right_sensor': 'offline generated right board',
            'ship_course_deg': ship_angle,
            'ship_speed_knots': gps_speed,
        },
    )

    _update_pressure_histories(
        state,
        pressure,
        PRESSURE_TREND_LIMIT,
        source_info={
            'mode': 'offline_mod',
            'pressure_source': 'offline generated pressure',
            'pressure_trend_source': 'calculated_from_pressure_history',
        },
    )

    _apply_offline_wave_buoy_data(state, now, ship_angle, water_temp)

    state['extra']['status'] = 'ТЕСТ'
    state['extra']['value_1'] = _walk(state['extra'].get('value_1', 1.1), 0.2, 0.0, 10.0, 2)
    state['extra']['value_2'] = _walk(state['extra'].get('value_2', 2.5), 0.2, 0.0, 10.0, 2)
    state['extra']['value_3'] = _walk(state['extra'].get('value_3', 3.7), 0.2, 0.0, 10.0, 2)
    state['extra']['note'] = 'Тестовые данные для проверки вкладок и графиков'
    return state


def _build_state(config, parsed_data: Dict[str, Dict[str, Any]], current_data: Dict[str, str], prev_state: Dict[str, Any]) -> Dict[str, Any]:
    state = deepcopy(prev_state)
    station_name = 'GMP-01'
    if config is not None:
        station_name = config.get('DEFAULT', 'station_name', fallback=station_name)

    temp_left = _find_sensor(parsed_data, 'temp', 'дтвц-4(л.б.)')
    temp_right = _find_sensor(parsed_data, 'дтвц-4(пр.б.)')
    press_source, press = _find_sensor_entry(parsed_data, 'press', 'дадц-4')
    gps = _find_sensor(parsed_data, 'gps')
    altitude = _find_sensor(parsed_data, 'altitude', 'днго-8')
    visibility = _find_sensor(parsed_data, 'visibility', 'дмдв-5')
    wind_left_source, wind_left = _find_sensor_entry(parsed_data, 'wind', 'дснвац-8(л.б.)', 'дснвфц-9(л.б.)')
    wind_right_source, wind_right = _find_sensor_entry(parsed_data, 'wind_nose', 'дснвац-8(пр.б.)', 'дснвфц-9(пр.б.)')
    water = _find_sensor(parsed_data, 'дтв-010', 'дтв-в')
    rain = _find_sensor(parsed_data, 'осадки', 'дко-01')
    uv = _find_sensor(parsed_data, 'сув-5', 'дк-3')

    now = datetime.now()
    any_live = any(bool(v) for v in current_data.values())
    state['station'] = station_name
    state['updated_at'] = now.strftime('%Y-%m-%d %H:%M:%S')
    state['system_status'] = 'ONLINE' if any_live else 'NO DATA'
    status_algorithm = _build_status_algorithm(
        config,
        current_data,
        previous_selected_side=prev_state.get('main', {}).get('selected_board', 'R'),
    )
    selected_board_override = status_algorithm.get('selected_board_override')
    state['status_indicator'] = {
        'level': status_algorithm.get('level', 'red'),
        'label': status_algorithm.get('label', 'Ошибка определения статуса датчиков'),
        'missing_sensors': status_algorithm.get('missing_sensors', []),
        'available_sensors': status_algorithm.get('available_sensors', []),
        'selected_board_override': selected_board_override,
        'details': status_algorithm.get('details', {}),
    }

    gps_course = str(_safe_get(gps, 'course', '0.0'))
    gps_speed = str(_safe_get(gps, 'speed', '0.0'))
    ship_angle = _to_float(gps_course)

    wind_payload = build_wind_bridge_payload(
        left_sensor=wind_left,
        right_sensor=wind_right,
        ship_course_deg=ship_angle,
        ship_speed_knots=gps_speed,
        selected_side_override=selected_board_override,
    )
    selected_side = wind_payload['selected_side']

    temp_air = round(_pick_board_value(
        temp_left, temp_right, 'temperature', selected_side,
        default=prev_state.get('main', {}).get('temperature_air', 0.0),
    ), 1)
    humidity = round(_pick_board_value(
        temp_left, temp_right, 'humidity', selected_side,
        default=prev_state.get('main', {}).get('humidity', 0.0),
    ), 1)
    dew_point_raw = _pick_board_value(temp_left, temp_right, 'dew_point', selected_side, default=float('nan'))
    dew_point = round(dew_point_raw, 1) if math.isfinite(dew_point_raw) else _calc_dew_point(temp_air, humidity)

    visibility_m = int(round(_to_float(_safe_get(visibility, 'visibility'))))
    water_temp = round(
        _to_float(_safe_get(water, 'tem_water'), prev_state.get('main', {}).get('water_temperature', 0.0)),
        1,
    )

    rainfall_intensity = _decode_rainfall_intensity_mm_h(rain)
    rainfall_acc = _decode_rainfall_accumulated_mm(rain)
    if rainfall_intensity is None:
        rainfall_value = prev_state.get('main', {}).get('rain_snow', 0.0)
        if rainfall_value in ('—', 'Н.Д', None):
            rainfall_value = 0.0
    else:
        rainfall_value = rainfall_intensity

    state['main']['selected_board'] = selected_side
    state['main']['temperature_left'] = round(_to_float(_safe_get(temp_left, 'temperature')), 1)
    state['main']['temperature_right'] = round(_to_float(_safe_get(temp_right, 'temperature')), 1)
    state['main']['humidity_left'] = round(_to_float(_safe_get(temp_left, 'humidity')), 1)
    state['main']['humidity_right'] = round(_to_float(_safe_get(temp_right, 'humidity')), 1)
    state['main']['dew_point_left'] = round(_to_float(_safe_get(temp_left, 'dew_point')), 1)
    state['main']['dew_point_right'] = round(_to_float(_safe_get(temp_right, 'dew_point')), 1)
    state['main']['temperature_air'] = temp_air
    state['main']['humidity'] = humidity
    state['main']['dew_point'] = dew_point
    state['main']['visibility_m'] = visibility_m
    pressure_hpa = round(_to_float(_safe_get(press, 'hpa')), 2)
    sensor_trend = _safe_get(press, 'pressure_trend')
    state['main']['pressure_hpa'] = pressure_hpa
    state['main']['qfe'] = round(_to_float(_safe_get(press, 'qfe')), 3)
    state['main']['qnh'] = round(_to_float(_safe_get(press, 'qnh')), 2)
    state['main']['cloud_base_1'] = int(round(_to_float(_safe_get(altitude, 'ngo1'))))
    state['main']['cloud_base_2'] = int(round(_to_float(_safe_get(altitude, 'ngo2'))))
    state['main']['cloud_base_3'] = int(round(_to_float(_safe_get(altitude, 'ngo3'))))
    state['main']['water_temperature'] = water_temp
    state['main']['rain_snow'] = round(_to_float(rainfall_value), 2)
    state['main']['rain_intensity_mm_h'] = None if rainfall_intensity is None else round(rainfall_intensity, 2)
    state['main']['rain_accumulated_mm'] = None if rainfall_acc is None else round(rainfall_acc, 2)

    state['gps'] = {
        'station_name': station_name,
        'lat': _safe_get(gps, 'latitude', '—'),
        'lon': _safe_get(gps, 'longitude', '—'),
        'course': gps_course,
        'speed': gps_speed,
        'date': now.strftime('%Y-%m-%d'),
        'time': now.strftime('%H:%M:%S'),
        'status': 'OK' if gps else ('NO DATA' if not any_live else 'WAIT'),
    }

    state['wind']['apparent'] = dict(wind_payload['apparent'])
    state['wind']['true'] = dict(wind_payload['true'])
    state['wind']['calculated_true'] = dict(wind_payload['true'])
    state['wind']['selected_apparent'] = dict(wind_payload['apparent'])
    state['wind']['selected_side'] = selected_side
    state['wind']['boards'] = dict(wind_payload['boards'])
    state['wind']['vector3d'] = dict(wind_payload['vector3d'])
    _update_wind_sector_histories(
        state,
        WIND_SECTOR_HISTORY_LIMIT,
        source_info={
            'mode': 'live',
            'left_sensor_name': wind_left_source or 'not_found',
            'left_sensor_raw': wind_left,
            'right_sensor_name': wind_right_source or 'not_found',
            'right_sensor_raw': wind_right,
            'ship_course_from': 'gps.course',
            'ship_course_deg': ship_angle,
            'ship_speed_from': 'gps.speed',
            'ship_speed_knots': gps_speed,
        },
    )

    _update_pressure_histories(
        state,
        pressure_hpa,
        PRESSURE_TREND_LIMIT,
        sensor_trend=sensor_trend,
        source_info={
            'mode': 'live',
            'sensor_name': press_source or 'not_found',
            'sensor_raw': press,
            'pressure_from': 'press.hpa',
            'trend_from': 'press.pressure_trend',
        },
    )

    state['actino']['left'] = {
        'pyranometer': _radiation_value(parsed_data, 'дсрц-2(л.б.)'),
        'dsrc3_direct': _radiation_value(parsed_data, 'дсрц-3(л.б.)(1)', 'дсрц-3(л.б.)'),
        'dsrc3_reverse': _radiation_value(parsed_data, 'дсрц-3(л.б.)(2)', 'дсрц-дв(л.б.)'),
        'longwave': _radiation_value(parsed_data, 'дсрц-дв(л.б.)'),
        'dfarc': _radiation_value(parsed_data, 'дфарц-2(л.б.)'),
    }
    state['actino']['right'] = {
        'pyranometer': _radiation_value(parsed_data, 'дсрц-2(пр.б.)'),
        'dsrc3_direct': _radiation_value(parsed_data, 'дсрц-3(пр.б.)(1)', 'дсрц-3(пр.б.)'),
        'dsrc3_reverse': _radiation_value(parsed_data, 'дсрц-3(пр.б.)(2)', 'дсрц-дв(пр.б.)'),
        'longwave': _radiation_value(parsed_data, 'дсрц-дв(пр.б.)'),
        'dfarc': _radiation_value(parsed_data, 'дфарц-2(пр.б.)'),
    }
    state['actino']['common'] = {
        'uv_index': round(_to_float(_safe_get(uv, 'index')), 1),
        'uv_radiation_wm2': round(_to_float(_safe_get(uv, 'rad')), 1),
        'uv_micro_wm2': round(_to_float(_safe_get(uv, 'urad')), 1),
    }

    buoy_payload = _find_buoy_payload(parsed_data)
    buoy_wave_online = _apply_buoy_wave_payload(state, buoy_payload)

    if not buoy_wave_online:
        buoy_online = bool(gps or water)
        state['buoy']['status'] = 'ONLINE' if buoy_online else 'НЕТ ДАННЫХ'
        state['buoy']['wave_height'] = round(_to_float(_safe_get(prev_state.get('buoy', {}), 'wave_height')), 2)
        state['buoy']['water_temp'] = water_temp
        state['buoy']['battery'] = int(round(_to_float(_safe_get(prev_state.get('buoy', {}), 'battery'))))
        state['buoy']['note'] = (
            'Волномерный буй не подключён; данные вкладки «Волномерные буи» ожидаются отдельно.'
            if buoy_online else
            'Гидрометрический комплекс не подключён к текущему проекту'
        )

    state['extra']['status'] = 'ONLINE' if uv else 'НЕТ ДАННЫХ'
    state['extra']['value_1'] = round(_to_float(_safe_get(uv, 'index')), 2)
    state['extra']['value_2'] = round(_to_float(_safe_get(uv, 'rad')), 2)
    state['extra']['value_3'] = round(_to_float(_safe_get(uv, 'urad')), 2)
    state['extra']['note'] = 'Дополнительные вкладки получают данные через bridge из текущих датчиков.'
    return state


def start_state_bridge(data_provider, config=None, poll_interval: float = 1.0):
    parser = SensorParser(data_provider)
    offline_mode = _is_offline_mode(config)

    def worker():
        local_state = deepcopy(initial_state)
        while True:
            try:
                if offline_mode:
                    local_state = _build_random_state(config, local_state)
                else:
                    parsed = parser.get_parsed_data()
                    current = data_provider.get_current_data()
                    local_state = _build_state(config, parsed, current, local_state)
                with lock:
                    initial_state.clear()
                    initial_state.update(local_state)
            except Exception as exc:
                with lock:
                    initial_state['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    initial_state['system_status'] = f'ERROR: {exc}'
            time.sleep(poll_interval)

    thread = threading.Thread(target=worker, name='lan-web-state-bridge', daemon=True)
    thread.start()
    return thread
