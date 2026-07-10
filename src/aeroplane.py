from __future__ import annotations


class Aeroplane:
    """Класс, представляющий самолет, с поддержкой инкапсуляции и валидации."""

    def __init__(self, callsign: str, origin_country: str, velocity: float, baro_altitude: float) -> None:
        # Валидация данных при инициализации
        if not isinstance(callsign, str) or not callsign.strip():
            raise ValueError("Позывной самолета должен быть непустой строкой")
        if not isinstance(origin_country, str) or not origin_country.strip():
            raise ValueError("Страна регистрации должна быть непустой строкой")

        # Скорость и высота могут быть None, если датчики самолета их не передали
        self.__callsign = callsign.strip()
        self.__origin_country = origin_country.strip()
        self.__velocity = float(velocity) if velocity is not None else 0.0
        self.__baro_altitude = float(baro_altitude) if baro_altitude is not None else 0.0

    def __str__(self) -> str:
        """Вывод информации о самолете."""
        return (
            f"Рейс: {self.callsign} | Страна: {self.origin_country} | "
            f"Скорость: {self.velocity} м/с | Высота: {self.baro_altitude} м"
        )

    # Геттеры для инкапсулированных атрибутов
    @property
    def callsign(self) -> str:
        return self.__callsign

    @property
    def origin_country(self) -> str:
        return self.__origin_country

    @property
    def velocity(self) -> float:
        return self.__velocity

    @property
    def baro_altitude(self) -> float:
        return self.__baro_altitude

    # Магические методы сравнения по высоте (базовое сравнение через операторы < и ==)
    def __lt__(self, other: Aeroplane) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.baro_altitude < other.baro_altitude

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.baro_altitude == other.baro_altitude

    # Именованные методы для кастомного сравнения по скорости и высоте
    def compare_by_velocity(self, other: Aeroplane) -> str:
        """Сравнивает два самолета по скорости полета."""
        if self.velocity > other.velocity:
            return f"Самолет {self.callsign} быстрее, чем {other.callsign}"
        elif self.velocity < other.velocity:
            return f"Самолет {other.callsign} быстрее, чем {self.callsign}"
        return f"Скорости самолетов {self.callsign} и {other.callsign} равны"

    def compare_by_altitude(self, other: Aeroplane) -> str:
        """Сравнивает два самолета по высоте полета."""
        if self.baro_altitude > other.baro_altitude:
            return f"Самолет {self.callsign} летит выше, чем {other.callsign}"
        elif self.baro_altitude < other.baro_altitude:
            return f"Самолет {other.callsign} летит выше, чем {self.callsign}"
        return f"Высоты полета самолетов {self.callsign} и {other.callsign} равны"

    @classmethod
    def cast_to_object_list(cls, raw_states: list | None) -> list[Aeroplane]:
        """Преобразует сырой список состояний от API в список объектов Aeroplane."""
        aeroplanes_list = []
        if not raw_states:
            return aeroplanes_list

        for state in raw_states:
            try:
                # Согласно документации OpenSky:
                # state[1] - callsign (позывной)
                # state[2] - origin_country (страна регистрации)
                # state[5] - longitude (может быть None)
                # state[9] - velocity (скорость в м/с)
                # state[7] - baro_altitude (высота в метрах)

                # Защита от пустых позывных, которые иногда шлет API
                callsign = state[1] if state[1] else "UNKNOWN"
                origin_country = state[2] if state[2] else "Unknown"
                velocity = state[9]
                baro_altitude = state[7]

                aeroplane = cls(
                    callsign=callsign,
                    origin_country=origin_country,
                    velocity=velocity,
                    baro_altitude=baro_altitude
                )
                aeroplanes_list.append(aeroplane)
            except (IndexError, ValueError, TypeError):
                # Если какая-то строка повреждена, пропускаем её, чтобы программа не падала
                continue

        return aeroplanes_list
