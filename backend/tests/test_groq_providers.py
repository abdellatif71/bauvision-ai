import pytest

from app.core.config import get_settings
from app.services.vision import GroqVisionProvider


def test_groq_vision_parser_accepts_json_fence() -> None:
    content = '''```json
{"observations": [], "image_quality_note": "Gut", "disclaimer": "Hinweis"}
```'''

    result = GroqVisionProvider._parse_result(content)

    assert result["observations"] == []
    assert result["image_quality_note"] == "Gut"


def test_groq_missing_api_key_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GROQ_API_KEY", "")
    monkeypatch.setenv("GROQ_VISION_MODEL", "qwen/qwen3.8-27b")
    get_settings.cache_clear()

    with pytest.raises(RuntimeError, match="GROQ_API_KEY ist nicht gesetzt"):
        GroqVisionProvider()

    get_settings.cache_clear()


def test_groq_text_model_is_rejected_for_vision(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_VISION_MODEL", "")
    monkeypatch.setenv("GROQ_MODEL", "openai/gpt-oss-120b")
    get_settings.cache_clear()

    with pytest.raises(RuntimeError, match="GROQ_VISION_MODEL ist nicht konfiguriert"):
        GroqVisionProvider()

    get_settings.cache_clear()


def test_groq_missing_vision_model_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_VISION_MODEL", "")
    get_settings.cache_clear()

    with pytest.raises(RuntimeError, match="GROQ_VISION_MODEL ist nicht konfiguriert"):
        GroqVisionProvider()

    get_settings.cache_clear()


def test_groq_uses_configured_vision_model(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_VISION_MODEL", "qwen/qwen3.8-27b")
    get_settings.cache_clear()

    provider = GroqVisionProvider()

    assert provider._model == "qwen/qwen3.8-27b"
    get_settings.cache_clear()
