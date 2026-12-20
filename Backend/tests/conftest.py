"""Shared fixtures for unit and integration tests."""

import json
from collections.abc import Callable, Iterator
from types import SimpleNamespace
from typing import Any

import pytest
from fastapi.testclient import TestClient

from config import Settings
from dependencies import get_settings
from main import app
from schemas.weather import WeatherReport
from services.ai_service import AiService

OPEN_METEO_TEST_URL = "https://open-meteo.test/v1/forecast"


@pytest.fixture
def make_weather_report() -> Callable[..., WeatherReport]:
    """Builds a WeatherReport with calm defaults; override only what a test needs."""

    def _make(**overrides: Any) -> WeatherReport:
        values: dict[str, Any] = {
            "latitude": 52.23,
            "longitude": 21.01,
            "temperature_c": 20.0,
            "wind_speed_kmh": 5.0,
            "precipitation_mm": 0.0,
            "weather_code": 0,
            "observed_at": "2026-06-01T12:00",
        }
        values.update(overrides)
        return WeatherReport(**values)

    return _make


@pytest.fixture
def open_meteo_payload() -> dict[str, Any]:
    """A valid Open-Meteo 'current' response body."""
    return {
        "current": {
            "time": "2026-06-01T12:00",
            "temperature_2m": 20.0,
            "wind_speed_10m": 5.0,
            "precipitation": 0.0,
            "weather_code": 0,
        }
    }


class FakeGeminiModels:
    """Stands in for genai.Client().aio.models; records calls, returns a canned reply."""

    def __init__(self) -> None:
        self.response_text: str | None = None
        self.error: Exception | None = None
        self.calls: list[dict[str, Any]] = []

    async def generate_content(self, **kwargs: Any) -> SimpleNamespace:
        self.calls.append(kwargs)
        if self.error is not None:
            raise self.error
        return SimpleNamespace(text=self.response_text)


class FakeGeminiClient:
    def __init__(self) -> None:
        self.models = FakeGeminiModels()
        self.aio = SimpleNamespace(models=self.models)

    def reply_with(self, payload: dict[str, Any]) -> None:
        self.models.response_text = json.dumps(payload)


@pytest.fixture
def fake_gemini_client() -> FakeGeminiClient:
    return FakeGeminiClient()


@pytest.fixture
def valid_ai_payload() -> dict[str, Any]:
    return {
        "summary": "Colony is healthy.",
        "risk_level": "low",
        "recommended_actions": ["Add a super within a week."],
        "weather_impact": "Good foraging weather.",
    }


@pytest.fixture
def ai_service(fake_gemini_client: FakeGeminiClient) -> AiService:
    return AiService(api_key="", model="test-model", client=fake_gemini_client)


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        gemini_api_key="test-key",
        gemini_model="test-model",
        open_meteo_url=OPEN_METEO_TEST_URL,
        _env_file=None,
    )


@pytest.fixture
def api_client(test_settings: Settings) -> Iterator[TestClient]:
    """TestClient with test settings; tests may add more dependency_overrides."""
    app.dependency_overrides[get_settings] = lambda: test_settings
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
