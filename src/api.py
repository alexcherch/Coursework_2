from abc import ABC, abstractmethod
import requests


class BaseAPI(ABC):
    """Абстрактный базовый класс для работы с API сервисов координат и полетов."""

    @abstractmethod
    def get_aeroplanes(self, country: str) -> list | None:
        """Получает информацию о самолетах для указанной страны."""
        pass


class AeroplanesAPI(BaseAPI):
    """Класс-коннектор для работы с API OpenStreetMap и OpenSky Network."""

    def __init__(self) -> None:
        self.openstreetmap_url = 'https://nominatim.openstreetmap.org/search'
        self.opensky_url = 'https://opensky-network.org/api/states/all?'

    def get_aeroplanes(self, country: str) -> list | None:
        """Подключается к API, получает координаты страны и список самолетов."""
        # 1. Получаем географические координаты страны из OpenStreetMap
        headers_nominatim = {
            'User-Agent': 'aeroplane-tracking-app/1.0',
        }
        params_nominatim = {
            'country': country,
            'format': 'json',
            'limit': 1,
        }

        try:
            response = requests.get(
                url=self.openstreetmap_url,
                params=params_nominatim,
                headers=headers_nominatim,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            if not data:
                print(f"Ошибка: Страна '{country}' не найдена в базе OpenStreetMap.")
                return None

            geo_coordinates = data[0].get('boundingbox')
            if not geo_coordinates or len(geo_coordinates) < 4:
                print(f"Ошибка: Не удалось получить границы координат для страны {country}.")
                return None

            # 2. Делаем запрос к OpenSky Network по полученным координатам
            params_opensky = {
                'lamin': geo_coordinates[0],
                'lamax': geo_coordinates[1],
                'lomin': geo_coordinates[2],
                'lomax': geo_coordinates[3],
            }

            response_opensky = requests.get(
                url=self.opensky_url,
                params=params_opensky,
                timeout=15
            )
            response_opensky.raise_for_status()
            opensky_data = response_opensky.json()

            # Возвращаем только сырой список состояний самолетов (массив states)
            return opensky_data.get('states', [])

        except requests.exceptions.RequestException as e:
            print(f"Сетевая ошибка при работе с API: {e}")
            return None
        except (ValueError, KeyError, IndexError) as e:
            print(f"Ошибка парсинга данных от API: {e}")
            return None
