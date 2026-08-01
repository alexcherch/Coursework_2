import json
from abc import ABC, abstractmethod
from pathlib import Path

from src.aeroplane import Aeroplane


class BaseSaver(ABC):
    """Базовый контракт хранилища: подключение и очистка данных."""

    @abstractmethod
    def connect_to_db(self) -> None:
        """Проверяет подключение к хранилищу данных."""
        pass

    @abstractmethod
    def clear_file(self) -> None:
        """Очищает хранилище от старых данных."""
        pass


class AeroplaneWriter(ABC):
    """Контракт записи и удаления отдельных самолетов в хранилище."""

    @abstractmethod
    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавляет информацию о самолете в хранилище."""
        pass

    @abstractmethod
    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаляет информацию о самолете из хранилища."""
        pass


class AeroplaneReader(ABC):
    """Контракт выборки самолетов из хранилища по критериям."""

    @abstractmethod
    def get_aeroplanes_by_criteria(self, criteria: dict) -> list[dict]:
        """Получает данные из хранилища по указанным критериям."""
        pass


class JSONSaver(BaseSaver, AeroplaneWriter, AeroplaneReader):
    """Класс для сохранения и управления информацией о самолетах в JSON-файле."""

    def __init__(self, file_name: str = "aeroplanes.json") -> None:
        """Инициализирует путь к JSON-файлу хранилища и создает его при отсутствии."""
        self.file_path = Path(__file__).parent.parent / "data" / file_name
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self._save_to_file([])

    def _read_file(self) -> list[dict]:
        """Внутренний приватный метод для чтения данных из файла."""
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
        if not isinstance(data, list):
            return []
        return [item for item in data if isinstance(item, dict)]

    def _save_to_file(self, data: list[dict]) -> None:
        """Внутренний приватный метод для записи данных в файл."""
        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавляет информацию о самолете в JSON-файл, избегая дубликатов."""
        if not isinstance(aeroplane, Aeroplane):
            raise TypeError("Можно добавлять только объекты класса Aeroplane")

        data = self._read_file()

        aeroplane_dict = {
            "callsign": aeroplane.callsign,
            "origin_country": aeroplane.origin_country,
            "velocity": aeroplane.velocity,
            "baro_altitude": aeroplane.baro_altitude,
        }

        if not any(item["callsign"] == aeroplane.callsign for item in data):
            data.append(aeroplane_dict)
            self._save_to_file(data)

    def get_aeroplanes_by_criteria(self, criteria: dict) -> list[dict]:
        """Получает данные из файла по указанной стране регистрации (критерию)."""
        data = self._read_file()
        if not criteria:
            return data

        filtered_data = []
        for item in data:
            match = True
            for key, value in criteria.items():
                current_value = item.get(key)
                if current_value is None:
                    current_value = ""

                if str(current_value).lower() != str(value).lower():
                    match = False
                    break
            if match:
                filtered_data.append(item)

        return filtered_data

    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаляет информацию о самолете из JSON-файла по его позывному."""
        if not isinstance(aeroplane, Aeroplane):
            raise TypeError("Можно удалять только объекты класса Aeroplane")

        data = self._read_file()
        updated_data = [item for item in data if item["callsign"] != aeroplane.callsign]

        if len(data) != len(updated_data):
            self._save_to_file(updated_data)

    def connect_to_db(self) -> None:
        """Заглушка метода подключения к БД."""
        pass

    def clear_file(self) -> None:
        """Публичный метод для полной очистки JSON-файла."""
        self._save_to_file([])
