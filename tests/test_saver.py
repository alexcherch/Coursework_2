from pathlib import Path

import pytest

from src.aeroplane import Aeroplane
from src.saver import JSONSaver


def test_json_saver_operations(tmp_path: Path) -> None:
    """Тест сохранения, фильтрации и удаления самолетов в изолированном JSON-файле."""
    test_file_name = "test_aeroplanes.json"
    saver = JSONSaver(file_name=test_file_name)

    saver.file_path = tmp_path / test_file_name
    saver._save_to_file([])

    plane = Aeroplane("TEST99", "Czech Republic", 150.0, 4000.0)

    # 1. Тест добавления
    saver.add_aeroplane(plane)
    criteria_match = saver.get_aeroplanes_by_criteria({"origin_country": "Czech Republic"})
    assert len(criteria_match) == 1
    assert criteria_match[0]["callsign"] == "TEST99"

    # 2. Тест добавления некорректного типа
    with pytest.raises(TypeError, match="Можно добавлять только объекты класса Aeroplane"):
        saver.add_aeroplane("Это не объект самолета")  # type: ignore[arg-type]

    # 3. Тест удаления
    saver.delete_aeroplane(plane)
    criteria_empty = saver.get_aeroplanes_by_criteria({"origin_country": "Czech Republic"})
    assert len(criteria_empty) == 0


def test_json_saver_invalid_delete() -> None:
    """Тест: попытка удаления некорректного типа вызывает TypeError."""
    saver = JSONSaver()
    with pytest.raises(TypeError, match="Можно удалять только объекты класса Aeroplane"):
        saver.delete_aeroplane("Строка вместо объекта")  # type: ignore[arg-type]


def test_json_saver_clear_file(tmp_path: Path) -> None:
    """Тест публичного метода полной очистки файла."""
    test_file_name = "test_clear.json"
    saver = JSONSaver(file_name=test_file_name)
    saver.file_path = tmp_path / test_file_name

    plane = Aeroplane("TEST1", "Russia", 100.0, 5000.0)
    saver.add_aeroplane(plane)
    assert len(saver.get_aeroplanes_by_criteria({})) == 1

    saver.clear_file()
    assert len(saver.get_aeroplanes_by_criteria({})) == 0
