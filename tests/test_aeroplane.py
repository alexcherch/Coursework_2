import pytest

from src.aeroplane import Aeroplane


def test_aeroplane_creation_and_properties() -> None:
    """Тест успешного создания самолета и проверки инкапсуляции."""
    plane = Aeroplane("UAL1621", "United States", 268.79, 10203.18)
    assert plane.callsign == "UAL1621"
    assert plane.origin_country == "United States"
    assert plane.velocity == 268.79
    assert plane.baro_altitude == 10203.18
    assert "Рейс: UAL1621" in str(plane)


def test_aeroplane_validation_raises_value_error() -> None:
    """Тест: некорректные данные при создании самолета вызывают ValueError."""
    with pytest.raises(ValueError, match="Позывной"):
        Aeroplane("", "Russia", 100.0, 5000.0)
    with pytest.raises(ValueError, match="Страна"):
        Aeroplane("FL123", "   ", 100.0, 5000.0)


def test_aeroplane_none_values_handling() -> None:
    """Тест: если датчики вернули None, значения безопасно переводятся в 0.0."""
    plane = Aeroplane("UNKNOWN", "Unknown", None, None)
    assert plane.velocity == 0.0
    assert plane.baro_altitude == 0.0


def test_aeroplane_comparisons() -> None:
    """Тест работы магических и именованных методов сравнения по высоте и скорости."""
    plane_low = Aeroplane("LOW1", "Russia", 200.0, 5000.0)
    plane_high = Aeroplane("HIGH1", "Canada", 250.0, 10000.0)

    assert plane_low < plane_high
    assert not (plane_high < plane_low)

    assert "быстрее, чем" in plane_high.compare_by_velocity(plane_low)
    assert "летит выше, чем" in plane_high.compare_by_altitude(plane_low)


def test_aeroplane_equality_and_hash() -> None:
    """Тест: равенство учитывает все поля, объекты хэшируемы, сравнение консистентно."""
    plane_a = Aeroplane("FL1", "Russia", 200.0, 5000.0)
    plane_b = Aeroplane("FL1", "Russia", 200.0, 5000.0)
    plane_c = Aeroplane("FL1", "Russia", 200.0, 6000.0)

    assert plane_a == plane_b
    assert plane_a != plane_c
    assert hash(plane_a) == hash(plane_b)
    assert {plane_a, plane_b} == {plane_a}
    assert not (plane_a < plane_b)
    assert plane_a < plane_c


def test_cast_to_object_list() -> None:
    """Тест класс-метода конвертации сырых данных API в объекты."""
    raw_data = [
        [
            "44032a",
            "AFL123  ",
            "Russian Federation",
            1720104000,
            1720104000,
            37.5,
            55.7,
            210.5,
            False,
            215.3,
            180.0,
            9100.0,
            None,
            9150.0,
            "1234",
            False,
            0,
        ],
    ]
    objects = Aeroplane.cast_to_object_list(raw_data)
    assert len(objects) == 1
    assert objects[0].callsign == "AFL123"
    assert objects[0].origin_country == "Russian Federation"
