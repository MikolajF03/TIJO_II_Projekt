"""FastAPI dependency providers.

Endpoints receive services through Depends(...), so tests can replace them
with app.dependency_overrides instead of calling real external APIs.
"""

from typing import Annotated

import httpx
from fastapi import Depends, Request

from config import Settings, settings
from services.ai_service import AiService
from services.alert_rules import default_rules
from services.weather_alert_service import WeatherAlertService
from services.weather_service import WeatherService


def get_settings() -> Settings:
    return settings


def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http_client


def get_weather_service(
    http_client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
    app_settings: Annotated[Settings, Depends(get_settings)],
) -> WeatherService:
    return WeatherService(
        http_client=http_client,
        base_url=app_settings.open_meteo_url,
    )


def get_weather_alert_service() -> WeatherAlertService:
    return WeatherAlertService(rules=default_rules())


def get_ai_service(
    app_settings: Annotated[Settings, Depends(get_settings)],
) -> AiService:
    return AiService(
        api_key=app_settings.gemini_api_key,
        model=app_settings.gemini_model,
    )
