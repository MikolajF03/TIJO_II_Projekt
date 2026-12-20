from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import Settings
from dependencies import (
    get_ai_service,
    get_settings,
    get_weather_alert_service,
    get_weather_service,
)
from schemas.ai_analysis import (
    AiProviderError,
    HiveNoteAnalysisRequest,
    HiveNoteAnalysisResponse,
)
from schemas.weather import WeatherProviderError, WeatherReport
from schemas.weather_alert import WeatherAlertReport
from services.ai_service import AiService
from services.weather_alert_service import WeatherAlertService
from services.weather_service import WeatherService

Latitude = Annotated[float, Query(ge=-90.0, le=90.0)]
Longitude = Annotated[float, Query(ge=-180.0, le=180.0)]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    async with httpx.AsyncClient() as client:
        app.state.http_client = client
        yield


app = FastAPI(title="SmartBee API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(WeatherProviderError)
@app.exception_handler(AiProviderError)
async def provider_error_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.get("/health")
async def health_check(
    app_settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, str]:
    return {
        "status": "ok",
        "gemini_configured": str(bool(app_settings.gemini_api_key)).lower(),
    }


@app.get("/weather", response_model=WeatherReport)
async def get_weather(
    lat: Latitude,
    lon: Longitude,
    weather_service: Annotated[WeatherService, Depends(get_weather_service)],
) -> WeatherReport:
    return await weather_service.get_current_weather(latitude=lat, longitude=lon)


@app.get("/weather/alerts", response_model=WeatherAlertReport)
async def get_weather_alerts(
    lat: Latitude,
    lon: Longitude,
    weather_service: Annotated[WeatherService, Depends(get_weather_service)],
    alert_service: Annotated[
        WeatherAlertService, Depends(get_weather_alert_service)
    ],
) -> WeatherAlertReport:
    report = await weather_service.get_current_weather(latitude=lat, longitude=lon)
    return alert_service.evaluate(report)


@app.post("/ai/analyze", response_model=HiveNoteAnalysisResponse)
async def analyze_hive_note(
    payload: HiveNoteAnalysisRequest,
    ai_service: Annotated[AiService, Depends(get_ai_service)],
) -> HiveNoteAnalysisResponse:
    return await ai_service.analyze_note(payload)
