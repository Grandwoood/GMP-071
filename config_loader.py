from configparser import ConfigParser
import os

def load_config(config_path):
    """Загрузка конфигурации из файла с поддержкой UTF-8"""
    config = ConfigParser()
    
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Конфигурационный файл не найден: {config_path}")
    
    encodings = ['utf-8', 'cp1251', 'latin-1', 'cp866']
    
    for encoding in encodings:
        try:
            config.read(config_path, encoding=encoding)
            sections = [s for s in config.sections() if s != 'DEFAULT']
            if sections:
                print(f"Конфиг успешно загружен в кодировке: {encoding}")
                break
        except UnicodeDecodeError:
            continue
        except Exception as e:
            print(f"Ошибка при чтении в кодировке {encoding}: {e}")
            continue
    else:
        print("Не удалось прочитать файл в указанных кодировках, пробуем системную...")
        config.read(config_path)
    
    # Валидация обязательных параметров
    required = ['PROTOCOL', 'IP', 'PORT', 'ENABLED']
    for section in config.sections():
        if section != 'DEFAULT':
            for param in required:
                if not config.has_option(section, param):
                    raise ValueError(f"Отсутствует параметр {param} в секции {section}")
            
            # Проверяем, есть ли команда опроса (необязательный параметр)
            if config.has_option(section, 'POLL_COMMAND'):
                print(f"Датчик {section} будет опрашиваться по команде: {config.get(section, 'POLL_COMMAND')}")
    
    return config
