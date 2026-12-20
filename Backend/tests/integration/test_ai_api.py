import pytest

from dependencies import get_ai_service
from main import app

pytestmark = pytest.mark.integration


@pytest.fixture
def ai_api_client(api_client, ai_service):
    """API client whose AiService talks to the fake Gemini client."""
    app.dependency_overrides[get_ai_service] = lambda: ai_service
    return api_client


def test_analyze_returns_structured_analysis(
    ai_api_client, fake_gemini_client, valid_ai_payload
):
    # Arrange
    fake_gemini_client.reply_with(valid_ai_payload)
    payload = {"note": "Queen seen, brood healthy, stores low."}

    # Act
    response = ai_api_client.post("/ai/analyze", json=payload)

    # Assert
    assert response.status_code == 200
    assert response.json() == valid_ai_payload


def test_analyze_forwards_weather_context_to_model(
    ai_api_client, fake_gemini_client, valid_ai_payload
):
    # Arrange
    fake_gemini_client.reply_with(valid_ai_payload)
    payload = {
        "note": "Bees defensive.",
        "temperature_c": 11.0,
        "wind_speed_kmh": 28.0,
        "precipitation_mm": 0.0,
    }

    # Act
    response = ai_api_client.post("/ai/analyze", json=payload)

    # Assert
    assert response.status_code == 200
    prompt = fake_gemini_client.models.calls[0]["contents"]
    assert "temperature_c: 11.0" in prompt
    assert "wind_speed_kmh: 28.0" in prompt


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"note": ""},
        {"note": "x" * 4001},
        {"note": "ok", "temperature_c": "warm"},
    ],
)
def test_analyze_rejects_invalid_request(ai_api_client, fake_gemini_client, payload):
    # Arrange
    fake_gemini_client.reply_with({})

    # Act
    response = ai_api_client.post("/ai/analyze", json=payload)

    # Assert
    assert response.status_code == 422
    assert fake_gemini_client.models.calls == []


def test_analyze_returns_502_when_model_fails(ai_api_client, fake_gemini_client):
    # Arrange
    fake_gemini_client.models.error = RuntimeError("service unavailable")

    # Act
    response = ai_api_client.post("/ai/analyze", json={"note": "Routine check."})

    # Assert
    assert response.status_code == 502
    assert "service unavailable" in response.json()["detail"]


def test_analyze_returns_502_on_invalid_model_output(
    ai_api_client, fake_gemini_client, valid_ai_payload
):
    # Arrange
    fake_gemini_client.reply_with({**valid_ai_payload, "risk_level": "critical"})

    # Act
    response = ai_api_client.post("/ai/analyze", json={"note": "Routine check."})

    # Assert
    assert response.status_code == 502
    assert "Failed to parse" in response.json()["detail"]


def test_analyze_returns_502_when_api_key_not_configured(api_client, test_settings):
    # Arrange
    test_settings.gemini_api_key = ""

    # Act
    response = api_client.post("/ai/analyze", json={"note": "Routine check."})

    # Assert
    assert response.status_code == 502
    assert "GEMINI_API_KEY" in response.json()["detail"]
