import pytest

from schemas.weather_alert import AlertCode, AlertLevel, WeatherAlert
from services.alert_rules import default_rules
from services.weather_alert_service import WeatherAlertService

pytestmark = pytest.mark.unit


class StubRule:
    """Rule that always returns the same predefined alert (or None)."""

    def __init__(self, alert: WeatherAlert | None) -> None:
        self._alert = alert

    def evaluate(self, report):
        return self._alert


def make_alert(code: AlertCode, level: AlertLevel) -> WeatherAlert:
    return WeatherAlert(code=code, level=level, message=f"{code} {level}")


def test_evaluate_returns_no_alerts_for_calm_weather(make_weather_report):
    # Arrange
    service = WeatherAlertService(rules=default_rules())
    report = make_weather_report()

    # Act
    result = service.evaluate(report)

    # Assert
    assert result.alerts == []
    assert result.overall_level == AlertLevel.NONE
    assert result.inspection_recommended is True


def test_evaluate_with_no_rules_returns_none_level(make_weather_report):
    # Arrange
    service = WeatherAlertService(rules=[])
    report = make_weather_report(temperature_c=-5.0)

    # Act
    result = service.evaluate(report)

    # Assert
    assert result.overall_level == AlertLevel.NONE
    assert result.alerts == []


def test_evaluate_keeps_inspection_recommended_for_warnings_only(
    make_weather_report,
):
    # Arrange
    warning = make_alert(AlertCode.STRONG_WIND, AlertLevel.WARNING)
    service = WeatherAlertService(rules=[StubRule(warning), StubRule(None)])
    report = make_weather_report()

    # Act
    result = service.evaluate(report)

    # Assert
    assert result.overall_level == AlertLevel.WARNING
    assert result.inspection_recommended is True
    assert result.alerts == [warning]


def test_evaluate_disables_inspection_when_any_alert_is_danger(
    make_weather_report,
):
    # Arrange
    warning = make_alert(AlertCode.STRONG_WIND, AlertLevel.WARNING)
    danger = make_alert(AlertCode.THUNDERSTORM, AlertLevel.DANGER)
    service = WeatherAlertService(rules=[StubRule(warning), StubRule(danger)])
    report = make_weather_report()

    # Act
    result = service.evaluate(report)

    # Assert
    assert result.overall_level == AlertLevel.DANGER
    assert result.inspection_recommended is False


def test_evaluate_sorts_alerts_from_most_severe(make_weather_report):
    # Arrange
    warning = make_alert(AlertCode.PRECIPITATION, AlertLevel.WARNING)
    danger = make_alert(AlertCode.LOW_TEMPERATURE, AlertLevel.DANGER)
    service = WeatherAlertService(rules=[StubRule(warning), StubRule(danger)])
    report = make_weather_report()

    # Act
    result = service.evaluate(report)

    # Assert
    assert [alert.level for alert in result.alerts] == [
        AlertLevel.DANGER,
        AlertLevel.WARNING,
    ]


def test_evaluate_collects_alerts_from_all_default_rules(make_weather_report):
    # Arrange
    service = WeatherAlertService(rules=default_rules())
    report = make_weather_report(
        temperature_c=5.0,
        wind_speed_kmh=45.0,
        precipitation_mm=3.0,
        weather_code=95,
    )

    # Act
    result = service.evaluate(report)

    # Assert
    codes = {alert.code for alert in result.alerts}
    assert codes == {
        AlertCode.LOW_TEMPERATURE,
        AlertCode.STRONG_WIND,
        AlertCode.PRECIPITATION,
        AlertCode.THUNDERSTORM,
    }


def test_evaluate_returns_original_weather_in_report(make_weather_report):
    # Arrange
    service = WeatherAlertService(rules=default_rules())
    report = make_weather_report(temperature_c=18.5)

    # Act
    result = service.evaluate(report)

    # Assert
    assert result.weather == report


@pytest.mark.parametrize(
    ("lower", "higher"),
    [
        (AlertLevel.NONE, AlertLevel.WARNING),
        (AlertLevel.WARNING, AlertLevel.DANGER),
    ],
)
def test_alert_level_severity_is_ordered(lower, higher):
    # Arrange / Act
    lower_severity = lower.severity
    higher_severity = higher.severity

    # Assert
    assert lower_severity < higher_severity
