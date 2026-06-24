import csv
import json
import math
import re
from typing import Dict, Any
"""
ДК-3: Ошибка - таймаут подключения
"""

class SensorParser:
    def __init__(self, data_provider):
        self.data_provider = data_provider

    def get_parsed_data(self) -> Dict[str, Dict[str, Any]]:
        raw_data = self.data_provider.get_current_data()
        parsed_data = {}
        
        for sensor_name, raw_str in raw_data.items():
            try:
                parsed = self._parse_sensor(sensor_name, raw_str)
                if parsed:
                    parsed_data[sensor_name] = parsed
            except Exception as e:
                print(f"[Ошибка парсинга {sensor_name}]: {str(e)} | Данные: '{raw_str}'")
        
        return parsed_data

    def _parse_sensor(self, sensor_name: str, raw_data: str) -> Dict[str, Any]:
        if not raw_data:
            return {}

        sensor_lower = sensor_name.lower().strip()
        

    
        if 'дтвц-4(пр.б.)' in sensor_lower or 'дтвц-4(л.б.)' in sensor_lower:
            return self._parse_temp(raw_data)

        if 'дфарц-2(пр.б.)' in sensor_lower or 'дфарц-2(л.б.)' in sensor_lower:
            return self._parse_foto_rad(raw_data)

        if 'gps' in sensor_lower:
            return self._parse_gps(raw_data)

        if 'дсрц-3(пр.б.)' in sensor_lower or 'дсрц-3(л.б.)' in sensor_lower:
            return self.parse_front_and_back_rad(raw_data)

        if 'дсрц-дв(пр.б.)' in sensor_lower or 'дсрц-дв(л.б.)' in sensor_lower:
            return self.parse_front_and_back_rad(raw_data)

        if 'дсрц-2(пр.б.)' in sensor_lower or 'дсрц-2(л.б.)' in sensor_lower:
            return self.parse_front_and_back_rad(raw_data)

        if 'дсрц-дв' in sensor_lower:
            return self.parse_front_and_back_rad(raw_data)
        
        if 'дко-01' in sensor_lower: # DATCHIk OSADkOv
            return self.parse_osadki(raw_data)

        if 'днго-8' in sensor_lower:
            return self._parse_altitude(raw_data)

        if 'дснвац-8(пр.б.)' in sensor_lower or 'дснвац-8(л.б.)' in sensor_lower:
            return self._parse_wind(raw_data)

        if 'дмдв-5' in sensor_lower:
            return self._parse_visibility(raw_data)

        if 'сув-5' in sensor_lower:
            return self._parse_UF(raw_data)

        if 'дснвфц-9(пр.б.)' in sensor_lower or 'дснвфц-9(л.б.)' in sensor_lower:
            return self._parse_wind(raw_data)

        if 'дтв-010' in sensor_lower:
            return self._parse_tem_water(raw_data)

        if any(alias in sensor_lower for alias in ('волномер', 'буй', 'буи', 'buoy', 'wave buoy', 'wavebuoy')):
            return self._parse_wave_buoy(raw_data)
        
        if 'дк-3' in sensor_lower:
            return self._parse_dk_3(raw_data)

        if 'дадц-4' in sensor_lower:
            return self._parse_pressure(raw_data)

        print(f"[Неизвестный тип датчика]: {sensor_name}")
        return {}


    @staticmethod
    def _normalize_buoy_key(key: str) -> str:
        key = str(key or '').strip().lower()
        key = key.replace('℃', 'c').replace('°', '')
        key = key.replace('1/10', 'one_tenth').replace('1/3', 'one_third')
        key = re.sub(r'\([^)]*\)', '', key)
        key = re.sub(r'[^a-zа-я0-9]+', '_', key).strip('_')
        return key

    @classmethod
    def _canonical_buoy_key(cls, key: str) -> str | None:
        normalized = cls._normalize_buoy_key(key)
        aliases = {
            'collection_time': 'collection_time',
            'time': 'collection_time',
            'timestamp': 'collection_time',
            'datetime': 'collection_time',
            'date_time': 'collection_time',
            'время': 'collection_time',
            'время_сбора_данных': 'collection_time',
            'дата_время': 'collection_time',
            'longitude': 'longitude',
            'lon': 'longitude',
            'lng': 'longitude',
            'долгота': 'longitude',
            'latitude': 'latitude',
            'lat': 'latitude',
            'широта': 'latitude',
            'wave_direction': 'wave_direction',
            'wave_dir': 'wave_direction',
            'direction': 'wave_direction',
            'направление_волн': 'wave_direction',
            'направление_волны': 'wave_direction',
            'voltage': 'voltage',
            'volt': 'voltage',
            'battery_voltage': 'voltage',
            'напряжение': 'voltage',
            'autonomy_time_hours': 'autonomy_time_hours',
            'autonomy_time': 'autonomy_time_hours',
            'autonomous_operation_time': 'autonomy_time_hours',
            'battery_life': 'autonomy_time_hours',
            'battery_runtime': 'autonomy_time_hours',
            'runtime_hours': 'autonomy_time_hours',
            'operating_time_hours': 'autonomy_time_hours',
            'operating_time': 'autonomy_time_hours',
            'время_автономной_работы': 'autonomy_time_hours',
            'автономная_работа': 'autonomy_time_hours',
            'автономность': 'autonomy_time_hours',
            'temp': 'temperature',
            'temperature': 'temperature',
            'температура': 'temperature',
            'swell_wave_period': 'swell_wave_period',
            'swell_period': 'swell_wave_period',
            'период_зыби': 'swell_wave_period',
            'swell_wave_height': 'swell_wave_height',
            'swell_height': 'swell_wave_height',
            'высота_зыби': 'swell_wave_height',
            'mean_wave_period': 'mean_wave_period',
            'mean_period': 'mean_wave_period',
            'средний_период_волны': 'mean_wave_period',
            'mean_wave_height': 'mean_wave_height',
            'mean_height': 'mean_wave_height',
            'средняя_высота_волны': 'mean_wave_height',
            'max_wave_period': 'max_wave_period',
            'maximum_wave_period': 'max_wave_period',
            'max_period': 'max_wave_period',
            'максимальный_период_волны': 'max_wave_period',
            'max_wave_height': 'max_wave_height',
            'maximum_wave_height': 'max_wave_height',
            'max_height': 'max_wave_height',
            'максимальная_высота_волны': 'max_wave_height',
            'one_tenth_wave_period': 'one_tenth_wave_period',
            'one_tenth_period': 'one_tenth_wave_period',
            'период_one_tenth_волн': 'one_tenth_wave_period',
            'one_tenth_wave_height': 'one_tenth_wave_height',
            'one_tenth_height': 'one_tenth_wave_height',
            'высота_one_tenth_волн': 'one_tenth_wave_height',
            'one_third_wave_period': 'one_third_wave_period',
            'one_third_period': 'one_third_wave_period',
            'период_one_third_волн': 'one_third_wave_period',
            'one_third_wave_height': 'one_third_wave_height',
            'one_third_height': 'one_third_wave_height',
            'высота_one_third_волн': 'one_third_wave_height',
        }
        return aliases.get(normalized)

    @classmethod
    def _parse_wave_buoy(cls, message: str) -> dict:
        """Парсит данные волномерного буя.

        Поддерживаются JSON-объект, строка с заголовком и значениями, а также строка
        значений в порядке: Collection Time, Longitude, Latitude, Wave Direction,
        Voltage, Temp, Swell/Mean/Max/1/10/1/3 period/height, Autonomy Time Hours.
        """
        if not message:
            return {}

        field_order = [
            'collection_time', 'longitude', 'latitude', 'wave_direction', 'voltage', 'temperature',
            'swell_wave_period', 'swell_wave_height', 'mean_wave_period', 'mean_wave_height',
            'max_wave_period', 'max_wave_height', 'one_tenth_wave_period', 'one_tenth_wave_height',
            'one_third_wave_period', 'one_third_wave_height', 'autonomy_time_hours'
        ]

        def clean_value(value):
            value = str(value).strip()
            return value if value else None

        def normalize_dict(data: dict) -> dict:
            result = {'raw': message}
            for key, value in data.items():
                canonical = cls._canonical_buoy_key(key)
                if canonical:
                    cleaned = clean_value(value)
                    if cleaned is not None:
                        result[canonical] = cleaned
            return result

        text = str(message).strip()

        try:
            json_data = json.loads(text)
            if isinstance(json_data, dict):
                return normalize_dict(json_data)
            if isinstance(json_data, list) and json_data and isinstance(json_data[0], dict):
                return normalize_dict(json_data[0])
        except Exception:
            pass

        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if not lines:
            return {'raw': message}

        delimiter = '\t' if any('\t' in line for line in lines) else (';' if any(';' in line for line in lines) else ',')

        def parse_row(line: str) -> list[str]:
            try:
                return [item.strip() for item in next(csv.reader([line], delimiter=delimiter))]
            except Exception:
                return [item.strip() for item in re.split(r'[;,\t]', line)]

        first_row = parse_row(lines[0])
        has_header = any(cls._canonical_buoy_key(cell) for cell in first_row)

        if has_header and len(lines) >= 2:
            headers = first_row
            values = parse_row(lines[1])
            return normalize_dict(dict(zip(headers, values)))

        values = first_row
        result = {'raw': message}
        for key, value in zip(field_order, values):
            cleaned = clean_value(value)
            if cleaned is not None:
                result[key] = cleaned
        return result


    @staticmethod
    def _calc_dew_point(temperature: float | None, humidity: float | None) -> float | None:
        if temperature is None or humidity is None or humidity <= 0:
            return None
        a = 17.27
        b = 237.7
        gamma = (a * temperature) / (b + temperature) + math.log(humidity / 100.0)
        return round((b * gamma) / (a - gamma), 1)

    @classmethod
    def _parse_temp(cls, message: str):
        humidity = None
        temperature = None
        humidity_match = re.search(r"HUM:(\d+\.\d+)", message)
        temperature_match = re.search(r"TEMP:(\d+\.\d+)", message)
        if humidity_match:
            humidity = float(humidity_match.group(1))
        if temperature_match:
            temperature = float(temperature_match.group(1))
        return {
            'temperature': temperature,
            'humidity': humidity,
            'dew_point': cls._calc_dew_point(temperature, humidity),
        }

    @staticmethod
    def _parse_foto_rad(hex_string: str) -> dict:
        if not hex_string or len(hex_string) < 8:
            return {'error': 'Недостаточно данных', 'raw': hex_string}
        
        try:
            # Извлекаем байты 01 28 (4 символа, начиная с позиции 4)
            # В строке "0904020128597F" это позиции 4-7: "0128"
            radiation_hex = hex_string[6:10]  # "0128"
            
            # Преобразуем hex в десятичное число
            radiation_value = int(radiation_hex, 16)  # 296
            
            return {
                'radiation_w_m2': radiation_value,
                'radiation_hex': radiation_hex,
                'raw': hex_string
            }
            
        except ValueError as e:
            return {'error': f'Ошибка преобразования: {e}', 'raw': hex_string}
        
    @staticmethod
    def _parse_gps(data: str):
        if not (data.startswith('$GNRMC') or data.startswith('$GPRMC')):
            return None
        parts = data.split(',')
        if len(parts) < 10:
            return None
        try:
            lat_deg = int(float(parts[3]) // 100)
            lat_min = float(parts[3]) % 100
            latitude = f"{lat_deg}°{round(lat_min, 3)}'"
            lon_deg = int(float(parts[5]) // 100)
            lon_min = float(parts[5]) % 100
            longitude = f"{lon_deg}°{round(lon_min, 3)}'"
            speed = parts[7] if parts[7] else '0'
            course = parts[8] if parts[8] else '0'
        except (ValueError, IndexError):
            return None
        return {
            'latitude': latitude,
            'longitude': longitude,
            'speed': speed,
            'course': course,
        }

    @staticmethod
    def parse_front_and_back_rad(hex_string: str) -> dict:
        if not hex_string or len(hex_string) < 8:
            return {'error': 'Недостаточно данных', 'raw': hex_string}
    
        try:
            radiation_hex = hex_string[6:10]  # "0128"
            # Преобразуем hex в десятичное число
            radiation_value = int(radiation_hex, 16)  # 296
            return {
                'radiation_w_m2': radiation_value,
                'radiation_hex': radiation_hex,
                'raw': hex_string
            }
        except ValueError as e:
            return {'error': f'Ошибка преобразования: {e}', 'raw': hex_string}

    @staticmethod
    def parse_dk_3(hex_string: str) -> dict:
        if not hex_string or len(hex_string) < 8:
            return {'error': 'Недостаточно данных'}
        
        result = {}
        
        # Разбиваем на байты (по 2 символа)
        bytes_list = [hex_string[i:i+2] for i in range(0, len(hex_string), 2)]
        
        # Парсим радиацию (байты 2 и 3, если считать с 0)
        radiation_hex = bytes_list[3] + bytes_list[4]  # "01" + "28" = "0128"
        result['index'] = int(radiation_hex, 16)/10
        result['index_hex'] = radiation_hex
        
        radiation_hex = bytes_list[5] + bytes_list[6]  # "01" + "28" = "0128"
        result['rad'] = int(radiation_hex, 16)/10
        result['rad_hex'] = radiation_hex

        radiation_hex = bytes_list[7] + bytes_list[8]  # "01" + "28" = "0128"
        result['urad'] = int(radiation_hex, 16)/10
        result['urad_hex'] = radiation_hex
        
        result['raw'] = hex_string
        result['bytes'] = bytes_list
        
        return result
    
    @staticmethod       
    def parse_osadki(hex_string: str) -> dict:
        if not hex_string or len(hex_string) < 8:
            return {'error': 'Недостаточно данных'}
        
        result = {}
        bytes_list = [hex_string[i:i+2] for i in range(0, len(hex_string), 2)]
        
        #5
        rain_hex = bytes_list[7] + bytes_list[8] + bytes_list[5] + bytes_list[6]
        result['rainfall_hex'] = rain_hex
            
        c,d,a,b = (int(rain_hex[i:i+2],16) for i in (0,2,4,6))
        w = (c<<24)|(d<<16)|(a<<8)|b
        s = -1 if w>>31 else 1
        e = ((w>>23)&0xFF)-127
        m = (w&0x7FFFFF)/8388608
        res = s * (1+m) * (2**e)
        result['rain_intensity_mm_h'] = res
        
        return result
    
    @staticmethod
    def _parse_altitude(data):
        parts = data.split()
        if len(parts) < 10:
            return None
        try:
            ngo1 = float(parts[5])
            ngo2 = float(parts[7])
            ngo3 = float(parts[9])
        except (ValueError, IndexError):
            return None
        return {'ngo3': ngo3, 'ngo2': ngo2, 'ngo1': ngo1}

    @staticmethod
    def _parse_wind(data: str) -> Dict[str, Any]:
        if data.startswith('$WIMWV'):
            parts = data.split(',')
            if len(parts) < 5:
                return {}
            try:
                direction = float(parts[1])
                speed = float(parts[3])
            except (ValueError, IndexError):
                return {}
            return {'direction': direction, 'speed': speed}
        parts = data.split()
        if len(parts) >= 2:
            try:
                return {'direction': float(parts[1]), 'speed': float(parts[0])}
            except Exception:
                return {}
        return {}

    @staticmethod
    def _parse_visibility(data):
        parts = data.split('-')
        try:
            visibility = float(parts[2])
        except (ValueError, IndexError):
            return None
        return {'visibility': visibility}
    
    @staticmethod
    def _parse_UF(hex_string: str) -> dict:
        if not hex_string or len(hex_string) < 8:
            return {'error': 'Недостаточно данных'}
        
        result = {}
        
        # Разбиваем на байты (по 2 символа)
        bytes_list = [hex_string[i:i+2] for i in range(0, len(hex_string), 2)]
        
        # Парсим радиацию (байты 2 и 3, если считать с 0)
        radiation_hex = bytes_list[3] + bytes_list[4]  # "01" + "28" = "0128"
        result['index'] = int(radiation_hex, 16)/10
        result['index_hex'] = radiation_hex
        
        radiation_hex = bytes_list[5] + bytes_list[6]  # "01" + "28" = "0128"
        result['rad'] = int(radiation_hex, 16)/10
        result['rad_hex'] = radiation_hex

        radiation_hex = bytes_list[7] + bytes_list[8]  # "01" + "28" = "0128"
        result['urad'] = int(radiation_hex, 16)*10
        result['urad_hex'] = radiation_hex
        
        result['raw'] = hex_string
    
        
        return result

    @staticmethod
    def _parse_tem_water(hex_string: str) -> dict:
        if not hex_string or len(hex_string) < 8:
            return {'error': 'Недостаточно данных', 'raw': hex_string}
        
        try:
           
            radiation_hex = hex_string[6:10]  # "0128"
            
            # Преобразуем hex в десятичное число
            radiation_value = int(radiation_hex, 16)/10  # 296
            
            return {
                'tem_water': radiation_value,
                'tem_water_hex': radiation_hex,
                'raw': hex_string
            }
            
        except ValueError as e:
            return {'error': f'Ошибка преобразования: {e}', 'raw': hex_string}

    @staticmethod
    def _parse_pressure(message: str):
        """Парсит строку ДАДЦ-4.

        В реальном потоке встречаются оба варианта разделителей:
        - ``1LDB213,1090.35HPA,1298.420QFE,1194.36QNH,10.5HPA*33``
        - ``1LDB213 1013.00HPA 1013.00QFE 29.92QNH 2.30HPA*33``

        Старый парсер искал барическую тенденцию только как ``,2.30HPA*``.
        Поэтому для строки с пробелами он отдавал ``pressure_trend=None``,
        а веб-интерфейс затем показывал резервный расчёт вместо значения датчика.
        """
        message = str(message or '')

        def parse_number(value: str):
            try:
                return float(str(value).replace(',', '.'))
            except Exception:
                return None

        hpa = None
        qnh = None
        qfe = None
        pressure_trend = None

        hpa_values = re.findall(r"([+-]?\d+(?:[\.,]\d+)?)\s*HPA", message, flags=re.IGNORECASE)
        qnh_match = re.search(r"([+-]?\d+(?:[\.,]\d+)?)\s*QNH", message, flags=re.IGNORECASE)
        qfe_match = re.search(r"([+-]?\d+(?:[\.,]\d+)?)\s*QFE", message, flags=re.IGNORECASE)
        pressure_trend_match = re.search(
            r"([+-]?\d+(?:[\.,]\d+)?)\s*HPA\s*\*",
            message,
            flags=re.IGNORECASE,
        )

        if hpa_values:
            hpa = parse_number(hpa_values[0])
        if qnh_match:
            qnh = parse_number(qnh_match.group(1))
        if qfe_match:
            qfe = parse_number(qfe_match.group(1))
        if pressure_trend_match and len(hpa_values) >= 2:
            pressure_trend = parse_number(pressure_trend_match.group(1))

        return {
            'hpa': hpa,
            'qnh': qnh,
            'qfe': qfe,
            'pressure_trend': pressure_trend,
        }

    

    

    
