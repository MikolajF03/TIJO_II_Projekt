from enum import StrEnum

from pydantic import BaseModel

from schemas.weather import WeatherReport


class AlertLevel(StrEnum):
    NONE = "none"
    WARNING = "warning"
    DANGER = "danger"

    @property
    def severity(self) -> int:
        return list(AlertLevel).index(self)


class AlertCode(StrEnum):
    LOW_TEMPERATURE = "low_temperature"
    HIGH_TEMPERATURE = "high_temperature"
    STRONG_WIND = "strong_wind"
    PRECIPITATION = "precipitation"
    THUNDERSTORM = "thunderstorm"


class WeatherAlert(BaseModel):
    code: AlertCode
    level: AlertLevel
    message: str


class WeatherAlertReport(BaseModel):
    weather: WeatherReport
    overall_level: AlertLevel
    inspection_recommended: bool
    alerts: list[WeatherAlert]
