import psycopg2

from src.aeroplane import Aeroplane
from src.saver import AeroplaneWriter, BaseSaver


class DBSaver(BaseSaver, AeroplaneWriter):
    """Класс для сохранения и управления информацией о странах и самолетах в БД PostgreSQL."""

    def __init__(self, connection_params: dict) -> None:
        """Инициализирует параметры подключения к базе данных PostgreSQL."""
        self.params = connection_params

    def connect_to_db(self) -> None:
        """Проверяет корректность подключения к базе данных PostgreSQL."""
        with psycopg2.connect(**self.params) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")

    def create_tables(self) -> None:
        """Создает таблицы countries и aeroplanes, если они отсутствуют в базе данных."""
        query = """
        CREATE TABLE IF NOT EXISTS countries (
            country_id SERIAL PRIMARY KEY,
            country_name VARCHAR(100) NOT NULL UNIQUE,
            lamin REAL NOT NULL,
            lamax REAL NOT NULL,
            lomin REAL NOT NULL,
            lomax REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS aeroplanes (
            aeroplane_id SERIAL PRIMARY KEY,
            callsign VARCHAR(20) NOT NULL,
            origin_country VARCHAR(100) NOT NULL,
            velocity REAL DEFAULT 0.0,
            baro_altitude REAL DEFAULT 0.0,
            country_id INTEGER REFERENCES countries(country_id) ON DELETE CASCADE
        );
        """
        with psycopg2.connect(**self.params) as conn:
            with conn.cursor() as cur:
                cur.execute(query)

    def clear_file(self) -> None:
        """Очищает таблицы стран и самолетов в БД перед новой синхронизацией данных."""
        with psycopg2.connect(**self.params) as conn:
            with conn.cursor() as cur:
                cur.execute("TRUNCATE TABLE countries RESTART IDENTITY CASCADE;")

    def insert_country(self, name: str, bbox: list) -> int:
        """
        Вставляет информацию о стране в таблицу countries.

        Возвращает сгенерированный идентификатор country_id.
        """
        query = """
        INSERT INTO countries (country_name, lamin, lamax, lomin, lomax)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (country_name) DO NOTHING
        RETURNING country_id;
        """
        with psycopg2.connect(**self.params) as conn:
            with conn.cursor() as cur:
                cur.execute(query, (name, float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3])))
                res = cur.fetchone()
                if res:
                    return int(res[0])
                cur.execute("SELECT country_id FROM countries WHERE country_name = %s;", (name,))
                res = cur.fetchone()
                return int(res[0]) if res else 0

    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавляет один самолет, связывая его со страной воздушного пространства при совпадении названия."""
        if not isinstance(aeroplane, Aeroplane):
            raise TypeError("Можно добавлять только объекты класса Aeroplane")
        country_id = self._get_country_id(aeroplane.origin_country)
        query = """
        INSERT INTO aeroplanes (callsign, origin_country, velocity, baro_altitude, country_id)
        VALUES (%s, %s, %s, %s, %s);
        """
        with psycopg2.connect(**self.params) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    query,
                    (
                        aeroplane.callsign,
                        aeroplane.origin_country,
                        aeroplane.velocity,
                        aeroplane.baro_altitude,
                        country_id,
                    ),
                )

    def _get_country_id(self, country_name: str) -> int | None:
        """Возвращает country_id по названию страны или None, если страна не найдена."""
        query = "SELECT country_id FROM countries WHERE country_name = %s;"
        with psycopg2.connect(**self.params) as conn:
            with conn.cursor() as cur:
                cur.execute(query, (country_name,))
                res = cur.fetchone()
                return int(res[0]) if res else None

    def insert_aeroplanes_batch(self, aeroplanes_data: list[tuple]) -> None:
        """Выполняет пакетную вставку списка самолетов для оптимизации скорости работы приложения."""
        query = """
        INSERT INTO aeroplanes (callsign, origin_country, velocity, baro_altitude, country_id)
        VALUES (%s, %s, %s, %s, %s);
        """
        with psycopg2.connect(**self.params) as conn:
            with conn.cursor() as cur:
                cur.executemany(query, aeroplanes_data)

    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаляет информацию о самолете из базы данных по его позывному."""
        query = "DELETE FROM aeroplanes WHERE callsign = %s;"
        with psycopg2.connect(**self.params) as conn:
            with conn.cursor() as cur:
                cur.execute(query, (aeroplane.callsign,))
