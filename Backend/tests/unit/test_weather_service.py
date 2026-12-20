from collections.abc import Callable

import httpx
import pytest

from schemas.weather import WeatherProviderError
from services.weather_service import WeatherService
from tests.conftest import OPEN_METEO_TEST_URL

pytestmark = pytest.mark.unit


def make_service(handler: Callable[[httpx.Request], httpx.Response]) -> WeatherService:
    """WeatherService backed by an in-memory transport instead of the network."""
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return WeatherService(http_client=client, base_url=OPEN_METEO_TEST_URL)


async def test_get_current_weather_maps_provider_fields(open_meteo_payload):
    # Arrange
    service = make_service(lambda _: httpx.Response(200, json=open_meteo_payload))

    # Act
    report = await service.get_current_weather(latitude=50.06, longitude=19.94)

    # Assert
    assert report.latitude == 50.06
    assert report.longitude == 19.94
    assert report.temperature_c == 20.0
    assert report.wind_speed_kmh == 5.0
    assert report.precipitation_mm == 0.0
    assert report.weather_code == 0
    assert report.observed_at == "2026-06-01T12:00"


async def test_get_current_weather_sends_coordinates_and_fields(open_meteo_payload):
    # Arrange
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json=open_meteo_payload)

    service = make_service(handler)

    # Act
    await service.get_current_weather(latitude=50.06, longitude=19.94)

    # Assert
    params = captured[0].url.params
    assert params["latitude"] == "50.06"
    assert params["longitude"] == "19.94"
    assert params["current"] == WeatherService.CURRENT_PARAMS


async def test_get_current_weather_raises_on_http_error():
    # Arrange
    service = make_service(lambda _: httpx.Response(503))

    # Act / Assert
    with pytest.raises(WeatherProviderError, match="Failed to fetch"):
        await service.get_current_weather(latitude=50.0, longitude=19.0)


async def test_get_current_weather_raises_on_connection_error():
    # Arrange
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    service = make_service(handler)

    # Act / Assert
    with pytest.raises(WeatherProviderError, match="Failed to fetch"):
        await service.get_current_weather(latitude=50.0, longitude=19.0)


async def test_get_current_weather_raises_on_non_json_body():
    # Arrange
    service = make_service(lambda _: httpx.Response(200, text="<html>oops</html>"))

    # Act / Assert
    with pytest.raises(WeatherProviderError, match="Failed to fetch"):
        await service.get_current_weather(latitude=50.0, longitude=19.0)


async def test_get_current_weather_raises_when_current_section_missing():
    # Arrange
    service = make_service(lambda _: httpx.Response(200, json={"hourly": {}}))

    # Act / Assert
    with pytest.raises(WeatherProviderError, match="Unexpected weather payload"):
        await service.get_current_weather(latitude=50.0, longitude=19.0)


async def test_get_current_weather_raises_when_field_missing(open_meteo_payload):
    # Arrange
    del open_meteo_payload["current"]["temperature_2m"]
    service = make_service(lambda _: httpx.Response(200, json=open_meteo_payload))

    # Act / Assert
    with pytest.raises(WeatherProviderError, match="Missing or invalid fields"):
        await service.get_current_weather(latitude=50.0, longitude=19.0)


async def test_get_current_weather_raises_when_field_has_wrong_type(
    open_meteo_payload,
):
    # Arrange
    open_meteo_payload["current"]["wind_speed_10m"] = "strong"
    service = make_service(lambda _: httpx.Response(200, json=open_meteo_payload))

    # Act / Assert
    with pytest.raises(WeatherProviderError, match="Missing or invalid fields"):
        await service.get_current_weather(latitude=50.0, longitude=19.0)
