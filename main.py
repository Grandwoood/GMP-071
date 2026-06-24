import os
import sys
from PyQt5.QtWidgets import QApplication, QMessageBox

from technical_logging import setup_technical_logging
from config_loader import load_config
from data_provider import DataProvider
from sensor_poller import SensorPoller
from main_window import WeatherApp
from lan_web.bridge import start_state_bridge
from lan_web.server import start_server_in_thread, print_access_info


def main():
    server = None
    app = None

    # Запуск всегда из папки программы, чтобы config.ini находился
    # и при двойном клике, и при запуске из другой рабочей директории.
    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)
    config_path = os.path.join(base_dir, 'config.ini')

    try:
        setup_technical_logging(config_path)
        config = load_config(config_path)
        data_provider = DataProvider()
        sensor_poller = SensorPoller(config, data_provider)

        # Веб-интерфейс не менялся: запускается как раньше, в фоне.
        start_state_bridge(data_provider, config=config)
        try:
            server, _ = start_server_in_thread()
            print_access_info()
        except Exception as web_exc:
            print(f'Веб-интерфейс не удалось запустить: {web_exc}')

        app = QApplication(sys.argv)
        window = WeatherApp(config, data_provider, sensor_poller)
        window.show()
        exit_code = app.exec_()

        if server is not None:
            server.shutdown()
            server.server_close()
        sys.exit(exit_code)

    except Exception as e:
        error_text = f'Ошибка запуска: {str(e)}'
        print(error_text)
        if app is None:
            app = QApplication(sys.argv)
        QMessageBox.critical(None, 'Ошибка запуска', error_text)
        if server is not None:
            server.shutdown()
            server.server_close()
        sys.exit(1)


if __name__ == '__main__':
    main()
