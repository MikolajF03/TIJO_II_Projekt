import pytest

pytestmark = pytest.mark.integration


def test_health_reports_ok_and_configured_gemini(api_client):
    # Arrange
    url = "/health"

    # Act
    response = api_client.get(url)

    # Assert
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "gemini_configured": "true"}


def test_health_reports_missing_gemini_key(api_client, test_settings):
    # Arrange
    test_settings.gemini_api_key = ""

    # Act
    response = api_client.get("/health")

    # Assert
    assert response.status_code == 200
    assert response.json()["gemini_configured"] == "false"
