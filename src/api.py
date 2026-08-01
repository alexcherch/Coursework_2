from abc import ABC, abstractmethod

import requests


class BaseAPI(ABC):
    """Абстрактный базовый класс для работы с API сервисов координат и полетов."""

    @abstractmethod
    def get_aeroplanes(self, country: str) -> tuple[list, list[str]] | None:
        """Получает список самолетов и координаты boundingbox для указанной страны."""
        pass


class AeroplanesAPI(BaseAPI):
    """Класс-коннектор для работы с API OpenStreetMap и OpenSky Network."""

    def __init__(self) -> None:
        """Инициализирует URL-адреса API OpenStreetMap Nominatim и OpenSky Network."""
        self.openstreetmap_url = "https://nominatim.openstreetmap.org/search"
        self.opensky_url = "https://opensky-network.org/api/states/all?"

    def get_aeroplanes(self, country: str) -> tuple[list, list[str]] | None:
        """Подключается к API, получает координаты страны и список самолетов."""
        headers_nominatim: dict[str, str] = {
            "User-Agent": "aeroplane-tracking-app/1.0",
        }
        params_nominatim: dict[str, str] = {
            "country": country,
            "format": "json",
            "limit": "1",
        }

        try:
            response = requests.get(
                url=self.openstreetmap_url, params=params_nominatim, headers=headers_nominatim, timeout=10
            )
            response.raise_for_status()
            data = response.json()

            if not data:
                print(f"Ошибка: Страна '{country}' не найдена в базе OpenStreetMap.")
                return None

            geo_coordinates: list[str] = data[0].get("boundingbox")
            if not geo_coordinates or len(geo_coordinates) < 4:
                print(f"Ошибка: Не удалось получить границы координат для страны {country}.")
                return None

            params_opensky: dict[str, str] = {
                "lamin": str(geo_coordinates[0]),
                "lamax": str(geo_coordinates[1]),
                "lomin": str(geo_coordinates[2]),
                "lomax": str(geo_coordinates[3]),
            }

            response_opensky = requests.get(url=self.opensky_url, params=params_opensky, timeout=15)
            response_opensky.raise_for_status()
            opensky_data = response_opensky.json()

            states = opensky_data.get("states")
            return (states, geo_coordinates) if isinstance(states, list) else ([], geo_coordinates)

        except requests.exceptions.RequestException as e:
            print(f"Сетевая ошибка при работе с API: {e}")
            return None
        except (ValueError, KeyError, IndexError, TypeError) as e:
            print(f"Ошибка парсинга данных от API: {e}")
            return None
