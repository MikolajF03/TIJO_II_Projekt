import httpx
import pytest
import respx

from tests.conftest import OPEN_METEO_TEST_URL

pytestmark = pytest.mark.integration


@respx.mock
def test_get_weather_returns_normalized_report(api_client, open_meteo_payload):
    # Arrange
    route = respx.get(OPEN_METEO_TEST_URL).mock(
        return_value=httpx.Response(200, json=open_meteo_payload)
    )

    # Act
    response = api_client.get("/weather", params={"lat": 50.06, "lon": 19.94})

    # Assert
    assert response.status_code == 200
    assert route.called
    assert response.json() == {
        "latitude": 50.06,
        "longitude": 19.94,
        "temperature_c": 20.0,
        "wind_speed_kmh": 5.0,
        "precipitation_mm": 0.0,
        "weather_code": 0,
        "observed_at": "2026-06-01T12:00",
    }


@pytest.mark.parametrize(
    "params",
    [
        {"lat": 90.1, "lon": 19.0},
        {"lat": 50.0, "lon": -180.1},
        {"lat": "abc", "lon": 19.0},
        {"lon": 19.0},
    ],
)
@respx.mock
def test_get_weather_rejects_invalid_coordinates(api_client, params):
    # Arrange
    route = respx.get(OPEN_METEO_TEST_URL)

    # Act
    response = api_client.get("/weather", params=params)

    # Assert
    assert response.status_code == 422
    assert not route.called


@respx.mock
def test_get_weather_returns_502_when_provider_fails(api_client):
    # Arrange
    respx.get(OPEN_METEO_TEST_URL).mock(return_value=httpx.Response(500))

    # Act
    response = api_client.get("/weather", params={"lat": 50.0, "lon": 19.0})

    # Assert
    assert response.status_code == 502
    assert "Failed to fetch weather data" in response.json()["detail"]


@respx.mock
def test_get_weather_returns_502_on_malformed_provider_payload(api_client):
    # Arrange
    respx.get(OPEN_METEO_TEST_URL).mock(
        return_value=httpx.Response(200, json={"unexpected": True})
    )

    # Act
    response = api_client.get("/weather", params={"lat": 50.0, "lon": 19.0})

    # Assert
    assert response.status_code == 502
    assert "Unexpected weather payload" in response.json()["detail"]
