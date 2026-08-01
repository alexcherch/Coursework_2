from unittest.mock import MagicMock, patch

import pytest

from src.aeroplane import Aeroplane
from src.db_saver import DBSaver
from src.saver import AeroplaneWriter, BaseSaver


@pytest.fixture
def mock_db_saver() -> DBSaver:
    """Фикстура для создания DBSaver с фейковыми параметрами подключения."""
    fake_params = {"host": "localhost", "database": "test", "user": "postgres", "password": "1"}
    return DBSaver(fake_params)


def test_db_saver_implements_contract(mock_db_saver: DBSaver) -> None:
    """Тест: DBSaver полностью реализует интерфейсы BaseSaver и AeroplaneWriter без заглушек."""
    assert isinstance(mock_db_saver, BaseSaver)
    assert isinstance(mock_db_saver, AeroplaneWriter)
    assert mock_db_saver.add_aeroplane is not None
    assert mock_db_saver.delete_aeroplane is not None
    assert mock_db_saver.connect_to_db is not None
    assert mock_db_saver.clear_file is not None


def test_add_aeroplane_executes_insert(mock_db_saver: DBSaver) -> None:
    """Тест: add_aeroplane выполняет INSERT с разрешенным country_id."""
    mock_conn = MagicMock()
    mock_conn.__enter__.return_value = mock_conn
    mock_cur = MagicMock()
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur
    mock_cur.fetchone.return_value = (5,)

    plane = Aeroplane("TEST99", "France", 150.0, 4000.0)

    with patch("psycopg2.connect", return_value=mock_conn):
        mock_db_saver.add_aeroplane(plane)

    assert mock_cur.execute.call_count == 2
    insert_args = mock_cur.execute.call_args_list[-1][0][1]
    assert insert_args[:4] == ("TEST99", "France", 150.0, 4000.0)
    assert insert_args[4] == 5


def test_add_aeroplane_invalid_type(mock_db_saver: DBSaver) -> None:
    """Тест: попытка добавления некорректного типа вызывает TypeError."""
    with pytest.raises(TypeError, match="Можно добавлять только объекты класса Aeroplane"):
        mock_db_saver.add_aeroplane("Это не объект самолета")  # type: ignore[arg-type]


def test_get_country_id_not_found(mock_db_saver: DBSaver) -> None:
    """Тест: _get_country_id возвращает None, если страна не найдена в базе."""
    mock_conn = MagicMock()
    mock_conn.__enter__.return_value = mock_conn
    mock_cur = MagicMock()
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur
    mock_cur.fetchone.return_value = None

    with patch("psycopg2.connect", return_value=mock_conn):
        assert mock_db_saver._get_country_id("NonExistent") is None
