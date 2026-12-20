import httpx
import pytest
import respx

from dependencies import get_weather_alert_service
from main import app
from services.alert_rules import WindRule
from services.weather_alert_service import WeatherAlertService
from tests.conftest import OPEN_METEO_TEST_URL

pytestmark = pytest.mark.integration


def mock_open_meteo(payload: dict, **current_overrides) -> None:
    payload["current"].update(current_overrides)
    respx.get(OPEN_METEO_TEST_URL).mock(
        return_value=httpx.Response(200, json=payload)
    )


@respx.mock
def test_alerts_recommend_inspection_in_calm_weather(api_client, open_meteo_payload):
    # Arrange
    mock_open_meteo(open_meteo_payload)

    # Act
    response = api_client.get("/weather/alerts", params={"lat": 50.0, "lon": 19.0})

    # Assert
    body = response.json()
    assert response.status_code == 200
    assert body["overall_level"] == "none"
    assert body["inspection_recommended"] is True
    assert body["alerts"] == []
    assert body["weather"]["temperature_c"] == 20.0


@respx.mock
def test_alerts_warn_about_strong_wind(api_client, open_meteo_payload):
    # Arrange
    mock_open_meteo(open_meteo_payload, wind_speed_10m=30.0)

    # Act
    response = api_client.get("/weather/alerts", params={"lat": 50.0, "lon": 19.0})

    # Assert
    body = response.json()
    assert body["overall_level"] == "warning"
    assert body["inspection_recommended"] is True
    assert [alert["code"] for alert in body["alerts"]] == ["strong_wind"]


@respx.mock
def test_alerts_block_inspection_during_thunderstorm_and_rain(
    api_client, open_meteo_payload
):
    # Arrange
    mock_open_meteo(open_meteo_payload, weather_code=95, precipitation=5.0)

    # Act
    response = api_client.get("/weather/alerts", params={"lat": 50.0, "lon": 19.0})

    # Assert
    body = response.json()
    assert body["overall_level"] == "danger"
    assert body["inspection_recommended"] is False
    assert {alert["code"] for alert in body["alerts"]} == {
        "thunderstorm",
        "precipitation",
    }


@respx.mock
def test_alerts_list_most_severe_first(api_client, open_meteo_payload):
    # Arrange
    mock_open_meteo(open_meteo_payload, temperature_2m=8.0, wind_speed_10m=26.0)

    # Act
    response = api_client.get("/weather/alerts", params={"lat": 50.0, "lon": 19.0})

    # Assert
    levels = [alert["level"] for alert in response.json()["alerts"]]
    assert levels == ["danger", "warning"]


@respx.mock
def test_alerts_use_overridden_alert_service(api_client, open_meteo_payload):
    # Arrange
    mock_open_meteo(open_meteo_payload, wind_speed_10m=10.0)
    strict_service = WeatherAlertService(
        rules=[WindRule(warning_from_kmh=5.0, danger_from_kmh=8.0)]
    )
    app.dependency_overrides[get_weather_alert_service] = lambda: strict_service

    # Act
    response = api_client.get("/weather/alerts", params={"lat": 50.0, "lon": 19.0})

    # Assert
    body = response.json()
    assert body["overall_level"] == "danger"
    assert body["alerts"][0]["code"] == "strong_wind"


@respx.mock
def test_alerts_reject_out_of_range_latitude(api_client):
    # Arrange
    route = respx.get(OPEN_METEO_TEST_URL)

    # Act
    response = api_client.get("/weather/alerts", params={"lat": -91.0, "lon": 19.0})

    # Assert
    assert response.status_code == 422
    assert not route.called


@respx.mock
def test_alerts_return_502_when_provider_unreachable(api_client):
    # Arrange
    respx.get(OPEN_METEO_TEST_URL).mock(
        side_effect=httpx.ConnectError("connection refused")
    )

    # Act
    response = api_client.get("/weather/alerts", params={"lat": 50.0, "lon": 19.0})

    # Assert
    assert response.status_code == 502
