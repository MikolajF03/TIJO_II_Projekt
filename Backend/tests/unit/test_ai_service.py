import pytest

from schemas.ai_analysis import AiProviderError, HiveNoteAnalysisRequest
from services.ai_service import AiService

pytestmark = pytest.mark.unit


def test_constructor_raises_when_api_key_missing_and_no_client():
    # Arrange
    blank_api_key = "   "

    # Act / Assert
    with pytest.raises(AiProviderError, match="GEMINI_API_KEY"):
        AiService(api_key=blank_api_key, model="test-model")


async def test_analyze_note_returns_parsed_response(
    ai_service, fake_gemini_client, valid_ai_payload
):
    # Arrange
    fake_gemini_client.reply_with(valid_ai_payload)
    request = HiveNoteAnalysisRequest(note="Queen seen, brood healthy.")

    # Act
    result = await ai_service.analyze_note(request)

    # Assert
    assert result.summary == valid_ai_payload["summary"]
    assert result.risk_level == "low"
    assert result.recommended_actions == valid_ai_payload["recommended_actions"]


async def test_analyze_note_sends_note_and_weather_in_prompt(
    ai_service, fake_gemini_client, valid_ai_payload
):
    # Arrange
    fake_gemini_client.reply_with(valid_ai_payload)
    request = HiveNoteAnalysisRequest(
        note="  Bees agitated.  ",
        temperature_c=12.5,
        wind_speed_kmh=30.0,
        precipitation_mm=0.4,
    )

    # Act
    await ai_service.analyze_note(request)

    # Assert
    prompt = fake_gemini_client.models.calls[0]["contents"]
    assert "Inspection note:\nBees agitated." in prompt
    assert "temperature_c: 12.5" in prompt
    assert "wind_speed_kmh: 30.0" in prompt
    assert "precipitation_mm: 0.4" in prompt


async def test_analyze_note_marks_weather_as_not_provided_when_missing(
    ai_service, fake_gemini_client, valid_ai_payload
):
    # Arrange
    fake_gemini_client.reply_with(valid_ai_payload)
    request = HiveNoteAnalysisRequest(note="Routine check.")

    # Act
    await ai_service.analyze_note(request)

    # Assert
    prompt = fake_gemini_client.models.calls[0]["contents"]
    assert "Weather context:\nnot provided" in prompt


async def test_analyze_note_uses_configured_model_and_json_output(
    ai_service, fake_gemini_client, valid_ai_payload
):
    # Arrange
    fake_gemini_client.reply_with(valid_ai_payload)
    request = HiveNoteAnalysisRequest(note="Routine check.")

    # Act
    await ai_service.analyze_note(request)

    # Assert
    call = fake_gemini_client.models.calls[0]
    assert call["model"] == "test-model"
    assert call["config"].response_mime_type == "application/json"


async def test_analyze_note_wraps_provider_exception(
    ai_service, fake_gemini_client
):
    # Arrange
    fake_gemini_client.models.error = RuntimeError("quota exceeded")
    request = HiveNoteAnalysisRequest(note="Routine check.")

    # Act / Assert
    with pytest.raises(AiProviderError, match="quota exceeded"):
        await ai_service.analyze_note(request)


@pytest.mark.parametrize("empty_text", [None, ""])
async def test_analyze_note_raises_on_empty_response(
    ai_service, fake_gemini_client, empty_text
):
    # Arrange
    fake_gemini_client.models.response_text = empty_text
    request = HiveNoteAnalysisRequest(note="Routine check.")

    # Act / Assert
    with pytest.raises(AiProviderError, match="Empty response"):
        await ai_service.analyze_note(request)


async def test_analyze_note_raises_on_invalid_json(
    ai_service, fake_gemini_client
):
    # Arrange
    fake_gemini_client.models.response_text = "this is not json"
    request = HiveNoteAnalysisRequest(note="Routine check.")

    # Act / Assert
    with pytest.raises(AiProviderError, match="Failed to parse"):
        await ai_service.analyze_note(request)


async def test_analyze_note_rejects_unknown_risk_level(
    ai_service, fake_gemini_client, valid_ai_payload
):
    # Arrange
    fake_gemini_client.reply_with({**valid_ai_payload, "risk_level": "extreme"})
    request = HiveNoteAnalysisRequest(note="Routine check.")

    # Act / Assert
    with pytest.raises(AiProviderError, match="Failed to parse"):
        await ai_service.analyze_note(request)


async def test_analyze_note_rejects_response_with_missing_field(
    ai_service, fake_gemini_client, valid_ai_payload
):
    # Arrange
    incomplete_payload = dict(valid_ai_payload)
    del incomplete_payload["summary"]
    fake_gemini_client.reply_with(incomplete_payload)
    request = HiveNoteAnalysisRequest(note="Routine check.")

    # Act / Assert
    with pytest.raises(AiProviderError, match="Failed to parse"):
        await ai_service.analyze_note(request)
