"""Запуск только веб-интерфейса с живыми датчиками проекта."""

from technical_logging import setup_technical_logging
from config_loader import load_config
from data_provider import DataProvider
from sensor_poller import SensorPoller
from lan_web.bridge import start_state_bridge
from lan_web.server import serve_forever


def _is_offline_mode(config) -> bool:
    try:
        value = str(config.get('DEFAULT', 'offline_mod', fallback='0')).strip().lower()
    except Exception:
        return False
    return value in {'1', 'true', 'yes', 'on'}


def main():
    setup_technical_logging('config.ini')
    config = load_config('config.ini')
    data_provider = DataProvider()
    sensor_poller = None

    if not _is_offline_mode(config):
        sensor_poller = SensorPoller(config, data_provider)
        sensor_poller.start()
    else:
        print('WEB OFFLINE MODE: включены случайные тестовые данные (offline_mod=1).')

    start_state_bridge(data_provider, config=config)
    try:
        serve_forever()
    finally:
        if sensor_poller is not None:
            sensor_poller.stop()
        data_provider.shutdown()


if __name__ == '__main__':
    main()
