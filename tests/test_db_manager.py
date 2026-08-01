from unittest.mock import MagicMock, patch

import pytest

from src.db_manager import DBManager


@pytest.fixture
def mock_db_manager() -> DBManager:
    """Фикстура для создания менеджера БД с фейковыми параметрами подключения."""
    fake_params = {"host": "localhost", "database": "test", "user": "postgres", "password": "1"}
    return DBManager(fake_params)


def test_get_avg_speed(mock_db_manager: DBManager) -> None:
    """Тест корректного получения и округления средней скорости."""
    mock_conn = MagicMock()
    # Правильно имитируем контекстный менеджер соединения (with psycopg2.connect() as conn)
    mock_conn.__enter__.return_value = mock_conn

    mock_cur = MagicMock()
    # Правильно имитируем контекстный менеджер курсора (with conn.cursor() as cur)
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur

    # Подставляем фейковый ответ от базы данных
    mock_cur.fetchone.return_value = (245.567,)

    with patch("psycopg2.connect", return_value=mock_conn):
        avg_speed = mock_db_manager.get_avg_speed()
        assert avg_speed == 245.57  # Проверяем округление до 2 знаков


def test_get_all_aeroplanes(mock_db_manager: DBManager) -> None:
    """Тест получения списка всех воздушных судов через DictCursor."""
    mock_conn = MagicMock()
    mock_conn.__enter__.return_value = mock_conn

    mock_cur = MagicMock()
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur

    # Имитируем ответ DictCursor в виде списка словарей
    mock_cur.fetchall.return_value = [
        {"callsign": "AFL123", "origin_country": "Russia", "velocity": 210.5, "baro_altitude": 9000.0}
    ]

    with patch("psycopg2.connect", return_value=mock_conn):
        results = mock_db_manager.get_all_aeroplanes()
        assert len(results) == 1
        assert results[0]["callsign"] == "AFL123"
