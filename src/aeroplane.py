from __future__ import annotations


class Aeroplane:
    """Класс, представляющий самолет, с поддержкой инкапсуляции и валидации."""

    def __init__(
        self, callsign: str, origin_country: str, velocity: float | None, baro_altitude: float | None
    ) -> None:
        """Создает самолет с валидацией позывного и страны, безопасно обрабатывая None-значения датчиков."""
        if not isinstance(callsign, str) or not callsign.strip():
            raise ValueError("Позывной самолета должен быть непустой строкой")
        if not isinstance(origin_country, str) or not origin_country.strip():
            raise ValueError("Страна регистрации должна быть непустой строкой")

        self.__callsign = callsign.strip()
        self.__origin_country = origin_country.strip()
        self.__velocity = float(velocity) if velocity is not None else 0.0
        self.__baro_altitude = float(baro_altitude) if baro_altitude is not None else 0.0

    def __str__(self) -> str:
        """Возвращает строковое представление информации о самолете."""
        return (
            f"Рейс: {self.callsign} | Страна: {self.origin_country} | "
            f"Скорость: {self.velocity} м/с | Высота: {self.baro_altitude} м"
        )

    @property
    def callsign(self) -> str:
        """Возвращает позывной самолета."""
        return self.__callsign

    @property
    def origin_country(self) -> str:
        """Возвращает страну регистрации самолета."""
        return self.__origin_country

    @property
    def velocity(self) -> float:
        """Возвращает скорость самолета в м/с."""
        return self.__velocity

    @property
    def baro_altitude(self) -> float:
        """Возвращает барометрическую высоту самолета в метрах."""
        return self.__baro_altitude

    def _comparison_key(self) -> tuple:
        """Возвращает кортеж всех полей для консистентного сравнения и хэширования."""
        return (self.__baro_altitude, self.__callsign, self.__origin_country, self.__velocity)

    def __lt__(self, other: object) -> bool:
        """Сравнивает самолеты для сортировки: сначала по высоте, затем по остальным полям."""
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self._comparison_key() < other._comparison_key()

    def __eq__(self, other: object) -> bool:
        """Считает самолеты равными только при полном совпадении всех полей."""
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return (self.__callsign, self.__origin_country, self.__velocity, self.__baro_altitude) == (
            other.__callsign,
            other.__origin_country,
            other.__velocity,
            other.__baro_altitude,
        )

    def __hash__(self) -> int:
        """Возвращает хэш на основе всех полей, согласованный с __eq__."""
        return hash((self.__callsign, self.__origin_country, self.__velocity, self.__baro_altitude))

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
        aeroplanes_list: list[Aeroplane] = []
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
                    callsign=callsign, origin_country=origin_country, velocity=velocity, baro_altitude=baro_altitude
                )
                aeroplanes_list.append(aeroplane)
            except (IndexError, ValueError, TypeError):
                continue

        return aeroplanes_list
