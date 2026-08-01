from configparser import ConfigParser
from pathlib import Path


def load_config(filename: str = "database.ini", section: str = "postgresql") -> dict:
    """Читает параметры подключения к базе данных из конфигурационного файла database.ini."""
    # Находим путь к файлу в корне проекта
    config_path = Path(__file__).parent.parent / filename

    parser = ConfigParser()
    if not config_path.exists():
        raise FileNotFoundError(f"Файл конфигурации {filename} не найден по пути {config_path}")

    parser.read(config_path, encoding="utf-8")

    db_params = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            # Исправлено: сохраняем ключ и его реальное значение из файла
            db_params[param[0]] = param[1]
    else:
        raise Exception(f"Секция [{section}] не найдена в файле {filename}")

    return db_params
