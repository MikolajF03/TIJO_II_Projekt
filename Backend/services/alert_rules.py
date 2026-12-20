"""Weather alert rules (Strategy pattern).

Each rule inspects a single aspect of a WeatherReport and returns an alert
or None. Thresholds are constructor arguments so they can be tuned and tested.
"""

from typing import Protocol

from schemas.weather import WeatherReport
from schemas.weather_alert import AlertCode, AlertLevel, WeatherAlert


class AlertRule(Protocol):
    def evaluate(self, report: WeatherReport) -> WeatherAlert | None: ...


class LowTemperatureRule:
    """Opening a hive in cold weather chills the brood."""

    def __init__(
        self,
        warning_below_c: float = 15.0,
        danger_below_c: float = 10.0,
    ) -> None:
        self._warning_below_c = warning_below_c
        self._danger_below_c = danger_below_c

    def evaluate(self, report: WeatherReport) -> WeatherAlert | None:
        temperature = report.temperature_c
        if temperature < self._danger_below_c:
            return WeatherAlert(
                code=AlertCode.LOW_TEMPERATURE,
                level=AlertLevel.DANGER,
                message=(
                    f"Temperature {temperature} °C is below "
                    f"{self._danger_below_c} °C. Do not open the hive."
                ),
            )
        if temperature < self._warning_below_c:
            return WeatherAlert(
                code=AlertCode.LOW_TEMPERATURE,
                level=AlertLevel.WARNING,
                message=(
                    f"Temperature {temperature} °C is below "
                    f"{self._warning_below_c} °C. Keep the inspection short."
                ),
            )
        return None


class HighTemperatureRule:
    """Very hot weather softens comb and stresses the colony."""

    def __init__(self, warning_above_c: float = 35.0) -> None:
        self._warning_above_c = warning_above_c

    def evaluate(self, report: WeatherReport) -> WeatherAlert | None:
        temperature = report.temperature_c
        if temperature > self._warning_above_c:
            return WeatherAlert(
                code=AlertCode.HIGH_TEMPERATURE,
                level=AlertLevel.WARNING,
                message=(
                    f"Temperature {temperature} °C is above "
                    f"{self._warning_above_c} °C. Inspect early in the day."
                ),
            )
        return None


class WindRule:
    """Strong wind makes bees defensive and cools open frames."""

    def __init__(
        self,
        warning_from_kmh: float = 25.0,
        danger_from_kmh: float = 40.0,
    ) -> None:
        self._warning_from_kmh = warning_from_kmh
        self._danger_from_kmh = danger_from_kmh

    def evaluate(self, report: WeatherReport) -> WeatherAlert | None:
        wind = report.wind_speed_kmh
        if wind >= self._danger_from_kmh:
            return WeatherAlert(
                code=AlertCode.STRONG_WIND,
                level=AlertLevel.DANGER,
                message=f"Wind {wind} km/h is too strong for an inspection.",
            )
        if wind >= self._warning_from_kmh:
            return WeatherAlert(
                code=AlertCode.STRONG_WIND,
                level=AlertLevel.WARNING,
                message=f"Wind {wind} km/h may make bees defensive.",
            )
        return None


class PrecipitationRule:
    """Rain gets into an open hive and keeps foragers at home."""

    def __init__(self, danger_from_mm: float = 2.0) -> None:
        self._danger_from_mm = danger_from_mm

    def evaluate(self, report: WeatherReport) -> WeatherAlert | None:
        precipitation = report.precipitation_mm
        if precipitation >= self._danger_from_mm:
            return WeatherAlert(
                code=AlertCode.PRECIPITATION,
                level=AlertLevel.DANGER,
                message=(
                    f"Precipitation {precipitation} mm. "
                    "Do not open the hive in the rain."
                ),
            )
        if precipitation > 0:
            return WeatherAlert(
                code=AlertCode.PRECIPITATION,
                level=AlertLevel.WARNING,
                message=f"Light precipitation {precipitation} mm.",
            )
        return None


class ThunderstormRule:
    """Open-Meteo WMO codes 95, 96 and 99 mean a thunderstorm."""

    THUNDERSTORM_CODES = frozenset({95, 96, 99})

    def evaluate(self, report: WeatherReport) -> WeatherAlert | None:
        if report.weather_code in self.THUNDERSTORM_CODES:
            return WeatherAlert(
                code=AlertCode.THUNDERSTORM,
                level=AlertLevel.DANGER,
                message="Thunderstorm reported. Postpone the inspection.",
            )
        return None


def default_rules() -> list[AlertRule]:
    return [
        LowTemperatureRule(),
        HighTemperatureRule(),
        WindRule(),
        PrecipitationRule(),
        ThunderstormRule(),
    ]
