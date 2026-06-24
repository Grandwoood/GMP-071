"""Общее состояние встроенного веб-интерфейса."""
import threading
from typing import Dict, Any, List

lock = threading.Lock()

initial_state: Dict[str, Any] = {
    "station": "GMP-01",
    "updated_at": None,
    "system_status": "NO DATA",
    "status_indicator": {
        "level": "green",
        "label": "Все датчики: данные есть",
        "missing_sensors": [],
        "available_sensors": [],
        "selected_board_override": None,
        "details": {},
    },
    "main": {
        "selected_board": "R",
        "temperature_air": 0.0,
        "temperature_left": 0.0,
        "temperature_right": 0.0,
        "humidity": 0.0,
        "humidity_left": 0.0,
        "humidity_right": 0.0,
        "dew_point": 0.0,
        "dew_point_left": 0.0,
        "dew_point_right": 0.0,
        "visibility_m": 0,
        "rain_snow": 0.0,
        "rain_intensity_mm_h": 0.0,
        "rain_accumulated_mm": 0.0,
        "water_temperature": 0.0,
        "pressure_hpa": 0.0,
        "qfe": 0.0,
        "qnh": 0.0,
        "pressure_trend": 0.0,
        "pressure_trend_hpa_3h": 0.0,
        "pressure_history_hpa": [],
        "pressure_trend_history": [],
        "direction_history": {
            "apparent": [],
            "true": [],
            "board_left": [],
            "board_right": [],
        },
        "cloud_base_1": 0,
        "cloud_base_2": 0,
        "cloud_base_3": 0,
    },
    "actino": {
        "left": {
            "pyranometer": 0,
            "dsrc3_direct": 0,
            "dsrc3_reverse": 0,
            "longwave": 0,
            "dfarc": 0,
        },
        "right": {
            "pyranometer": 0,
            "dsrc3_direct": 0,
            "dsrc3_reverse": 0,
            "longwave": 0,
            "dfarc": 0,
        },
        "common": {
            "uv_index": 0.0,
            "uv_radiation_wm2": 0.0,
            "uv_micro_wm2": 0.0,
        }
    },
    "wind": {
        "selected_side": "R",
        "apparent": {
            "direction": 0.0,
            "speed": 0.0,
            "ship_angle": 0.0,
            "selected_side": "R",
            "sector": None,
            "sector_10min": None,
            "sector_2min": None,
        },
        "selected_apparent": {
            "direction": 0.0,
            "speed": 0.0,
            "ship_angle": 0.0,
            "selected_side": "R",
            "sector": None,
            "sector_10min": None,
            "sector_2min": None,
        },
        "true": {
            "direction": 0.0,
            "speed": 0.0,
            "ship_angle": 0.0,
            "sector": None,
            "sector_10min": None,
            "sector_2min": None,
        },
        "calculated_true": {
            "direction": 0.0,
            "speed": 0.0,
            "ship_angle": 0.0,
            "relative_angle": 0.0,
            "sector": None,
            "sector_10min": None,
            "sector_2min": None,
        },
        "boards": {
            "left": {
                "direction": 0.0,
                "speed": 0.0,
                "ship_angle": 0.0,
                "sector": None,
                "sector_10min": None,
                "sector_2min": None,
            },
            "right": {
                "direction": 0.0,
                "speed": 0.0,
                "ship_angle": 0.0,
                "sector": None,
                "sector_10min": None,
                "sector_2min": None,
            },
        },
        "vector3d": {
            "x": 0.0,
            "y": 0.0,
            "z": 0.0,
        },
        "pressure_trend_history": [],
        "direction_history": {
            "apparent": [],
            "true": [],
            "board_left": [],
            "board_right": [],
        },
        "direction_history_2min": {
            "apparent": [],
            "true": [],
            "board_left": [],
            "board_right": [],
        }
    },
    "buoy": {
        "status": "НЕТ ДАННЫХ",
        "collection_time": "Н.Д",
        "longitude": "Н.Д",
        "latitude": "Н.Д",
        "wave_direction": "Н.Д",
        "voltage": "Н.Д",
        "temperature": "Н.Д",
        "autonomy_time_hours": "Н.Д",
        "swell_wave_period": "Н.Д",
        "swell_wave_height": "Н.Д",
        "mean_wave_period": "Н.Д",
        "mean_wave_height": "Н.Д",
        "max_wave_period": "Н.Д",
        "max_wave_height": "Н.Д",
        "one_tenth_wave_period": "Н.Д",
        "one_tenth_wave_height": "Н.Д",
        "one_third_wave_period": "Н.Д",
        "one_third_wave_height": "Н.Д",
        "wave_height": 0.0,
        "water_temp": 0.0,
        "battery": 0,
        "note": "Ожидается подключение гидрометрического комплекса",
    },
    "extra": {
        "status": "НЕТ ДАННЫХ",
        "value_1": 0.0,
        "value_2": 0.0,
        "value_3": 0.0,
        "note": "Дополнительные модули ещё не подключены",
    },
    "gps": {
        "station_name": "GMP-01",
        "lat": "—",
        "lon": "—",
        "course": "0.0",
        "speed": "0.0",
        "date": "—",
        "time": "—",
        "status": "НЕТ ДАННЫХ",
    }
}


def push_history(series: List[float], value: float, limit: int) -> None:
    series.append(round(float(value), 2))
    if len(series) > limit:
        del series[:len(series) - limit]
