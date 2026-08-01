import psycopg2
from psycopg2.extras import DictCursor


class DBManager:
    """Класс для выполнения аналитических запросов и извлечения информации из БД PostgreSQL."""

    def __init__(self, connection_params: dict) -> None:
        """Инициализирует менеджер параметров подключения к базе данных."""
        self.params = connection_params

    def _execute_select(self, query: str, params: tuple | None = None) -> list[dict]:
        """Внутренний приватный метод для безопасного выполнения SELECT-запросов."""
        with psycopg2.connect(**self.params) as conn:
            with conn.cursor(cursor_factory=DictCursor) as cur:
                cur.execute(query, params)
                return [dict(row) for row in cur.fetchall()]

    def get_countries_and_aeroplanes_count(self) -> list[dict]:
        """Получает список всех стран и количество активных самолетов в их воздушных пространствах."""
        query = """
        SELECT c.country_name, COUNT(a.aeroplane_id) AS aeroplanes_count
        FROM countries c
        LEFT JOIN aeroplanes a ON c.country_id = a.country_id
        GROUP BY c.country_name
        ORDER BY aeroplanes_count DESC;
        """
        return self._execute_select(query)

    def get_all_aeroplanes(self) -> list[dict]:
        """Получает полный список всех воздушных судов, сохраненных в базе данных."""
        query = """
        SELECT callsign, origin_country, velocity, baro_altitude
        FROM aeroplanes;
        """
        return self._execute_select(query)

    def get_avg_speed(self) -> float:
        """Вычисляет среднюю скорость полета по всем зарегистрированным самолетам."""
        query = "SELECT AVG(velocity) FROM aeroplanes;"
        with psycopg2.connect(**self.params) as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                res = cur.fetchone()
                return round(float(res[0]), 2) if res and res[0] is not None else 0.0

    def get_aeroplanes_with_higher_speed(self) -> list[dict]:
        """Получает список всех самолетов, у которых текущая скорость выше средней скорости всех судов."""
        query = """
        SELECT callsign, origin_country, velocity, baro_altitude
        FROM aeroplanes
        WHERE velocity > (SELECT AVG(velocity) FROM aeroplanes)
        ORDER BY velocity DESC;
        """
        return self._execute_select(query)

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[dict]:
        """Получает список самолетов, в позывном (callsign) которых содержатся переданные символы."""
        query = """
        SELECT callsign, origin_country, velocity, baro_altitude
        FROM aeroplanes
        WHERE callsign LIKE %s
        ORDER BY callsign;
        """
        search_param = f"%{keyword.strip()}%"
        return self._execute_select(query, (search_param,))
