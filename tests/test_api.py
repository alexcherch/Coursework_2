from unittest.mock import MagicMock, patch

import requests

from src.api import AeroplanesAPI


def test_get_aeroplanes_success() -> None:
    """Тест успешного сценария получения данных от API."""
    api = AeroplanesAPI()

    mock_response_osm = MagicMock()
    mock_response_osm.json.return_value = [{"boundingbox": ["45.0", "50.0", "-10.0", "-5.0"]}]

    mock_response_opensky = MagicMock()
    mock_response_opensky.json.return_value = {
        "states": [
            [
                "44032a",
                "AFL123  ",
                "Russia",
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
            ]
        ]
    }

    with patch("requests.get") as mock_get:
        mock_get.side_effect = [mock_response_osm, mock_response_opensky]

        result = api.get_aeroplanes("Russia")

        assert result is not None
        states, bbox = result
        assert len(states) == 1
        assert states[0][1].strip() == "AFL123"
        assert bbox == ["45.0", "50.0", "-10.0", "-5.0"]
        assert mock_get.call_count == 2


def test_get_aeroplanes_country_not_found() -> None:
    """Тест сценария, когда страна не найдена в OpenStreetMap."""
    api = AeroplanesAPI()

    mock_response_osm = MagicMock()
    mock_response_osm.json.return_value = []

    with patch("requests.get") as mock_get:
        mock_get.return_value = mock_response_osm

        result = api.get_aeroplanes("NonExistentCountry")

        assert result is None
        mock_get.assert_called_once()


def test_get_aeroplanes_network_error() -> None:
    """Тест обработки сетевого исключения requests.exceptions.RequestException."""
    api = AeroplanesAPI()

    with patch("requests.get") as mock_get:
        mock_get.side_effect = requests.exceptions.RequestException("No internet connection")

        result = api.get_aeroplanes("Canada")

        assert result is None
