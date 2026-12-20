import pytest

from schemas.weather_alert import AlertCode, AlertLevel
from services.alert_rules import (
    HighTemperatureRule,
    LowTemperatureRule,
    PrecipitationRule,
    ThunderstormRule,
    WindRule,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("temperature_c", "expected_level"),
    [
        (9.9, AlertLevel.DANGER),
        (10.0, AlertLevel.WARNING),
        (14.9, AlertLevel.WARNING),
    ],
)
def test_low_temperature_rule_returns_alert_below_thresholds(
    make_weather_report, temperature_c, expected_level
):
    # Arrange
    rule = LowTemperatureRule()
    report = make_weather_report(temperature_c=temperature_c)

    # Act
    alert = rule.evaluate(report)

    # Assert
    assert alert is not None
    assert alert.code == AlertCode.LOW_TEMPERATURE
    assert alert.level == expected_level


def test_low_temperature_rule_returns_none_at_comfortable_temperature(
    make_weather_report,
):
    # Arrange
    rule = LowTemperatureRule()
    report = make_weather_report(temperature_c=15.0)

    # Act
    alert = rule.evaluate(report)

    # Assert
    assert alert is None


def test_low_temperature_rule_uses_custom_thresholds(make_weather_report):
    # Arrange
    rule = LowTemperatureRule(warning_below_c=20.0, danger_below_c=18.0)
    report = make_weather_report(temperature_c=17.0)

    # Act
    alert = rule.evaluate(report)

    # Assert
    assert alert is not None
    assert alert.level == AlertLevel.DANGER


@pytest.mark.parametrize(
    ("temperature_c", "expects_alert"),
    [(35.0, False), (35.1, True)],
)
def test_high_temperature_rule_warns_only_above_threshold(
    make_weather_report, temperature_c, expects_alert
):
    # Arrange
    rule = HighTemperatureRule()
    report = make_weather_report(temperature_c=temperature_c)

    # Act
    alert = rule.evaluate(report)

    # Assert
    assert (alert is not None) is expects_alert
    if expects_alert:
        assert alert.code == AlertCode.HIGH_TEMPERATURE
        assert alert.level == AlertLevel.WARNING


@pytest.mark.parametrize(
    ("wind_speed_kmh", "expected_level"),
    [
        (24.9, None),
        (25.0, AlertLevel.WARNING),
        (39.9, AlertLevel.WARNING),
        (40.0, AlertLevel.DANGER),
    ],
)
def test_wind_rule_maps_speed_to_alert_level(
    make_weather_report, wind_speed_kmh, expected_level
):
    # Arrange
    rule = WindRule()
    report = make_weather_report(wind_speed_kmh=wind_speed_kmh)

    # Act
    alert = rule.evaluate(report)

    # Assert
    actual_level = alert.level if alert else None
    assert actual_level == expected_level


@pytest.mark.parametrize(
    ("precipitation_mm", "expected_level"),
    [
        (0.0, None),
        (0.1, AlertLevel.WARNING),
        (1.9, AlertLevel.WARNING),
        (2.0, AlertLevel.DANGER),
    ],
)
def test_precipitation_rule_maps_amount_to_alert_level(
    make_weather_report, precipitation_mm, expected_level
):
    # Arrange
    rule = PrecipitationRule()
    report = make_weather_report(precipitation_mm=precipitation_mm)

    # Act
    alert = rule.evaluate(report)

    # Assert
    actual_level = alert.level if alert else None
    assert actual_level == expected_level


@pytest.mark.parametrize("weather_code", [95, 96, 99])
def test_thunderstorm_rule_returns_danger_for_storm_codes(
    make_weather_report, weather_code
):
    # Arrange
    rule = ThunderstormRule()
    report = make_weather_report(weather_code=weather_code)

    # Act
    alert = rule.evaluate(report)

    # Assert
    assert alert is not None
    assert alert.code == AlertCode.THUNDERSTORM
    assert alert.level == AlertLevel.DANGER


@pytest.mark.parametrize("weather_code", [0, 3, 61, 94])
def test_thunderstorm_rule_ignores_other_codes(make_weather_report, weather_code):
    # Arrange
    rule = ThunderstormRule()
    report = make_weather_report(weather_code=weather_code)

    # Act
    alert = rule.evaluate(report)

    # Assert
    assert alert is None
