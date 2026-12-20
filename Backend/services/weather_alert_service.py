from collections.abc import Sequence

from schemas.weather import WeatherReport
from schemas.weather_alert import AlertLevel, WeatherAlert, WeatherAlertReport
from services.alert_rules import AlertRule


class WeatherAlertService:
    """Evaluates weather against alert rules and decides if inspection is advised."""

    def __init__(self, rules: Sequence[AlertRule]) -> None:
        self._rules = list(rules)

    def evaluate(self, report: WeatherReport) -> WeatherAlertReport:
        alerts = self._collect_alerts(report)
        overall_level = self._highest_level(alerts)
        return WeatherAlertReport(
            weather=report,
            overall_level=overall_level,
            inspection_recommended=overall_level != AlertLevel.DANGER,
            alerts=alerts,
        )

    def _collect_alerts(self, report: WeatherReport) -> list[WeatherAlert]:
        alerts = (rule.evaluate(report) for rule in self._rules)
        found = [alert for alert in alerts if alert is not None]
        return sorted(found, key=lambda alert: alert.level.severity, reverse=True)

    @staticmethod
    def _highest_level(alerts: Sequence[WeatherAlert]) -> AlertLevel:
        if not alerts:
            return AlertLevel.NONE
        return max((alert.level for alert in alerts), key=lambda level: level.severity)
