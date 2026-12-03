from app.core.config import get_settings
from app.services.interfaces import LLMProvider, SpeechToTextProvider, VisionProvider
from app.services.mock_providers import MockLLMProvider
from app.services.speech import GroqSpeechToTextProvider, MockSpeechToTextProvider
from app.services.vision import GroqVisionProvider, MockVisionProvider


def _get_mode() -> str:
    mode = get_settings().AI_PROVIDER_MODE.strip().lower()
    if mode not in {"mock", "groq"}:
        raise RuntimeError(
            f"AI_PROVIDER_MODE={mode!r} wird nicht unterstützt. Verwende 'mock' oder 'groq'."
        )
    return mode


def get_vision_provider() -> VisionProvider:
    return GroqVisionProvider() if _get_mode() == "groq" else MockVisionProvider()


def get_stt_provider() -> SpeechToTextProvider:
    return GroqSpeechToTextProvider() if _get_mode() == "groq" else MockSpeechToTextProvider()


def get_llm_provider() -> LLMProvider:
    return MockLLMProvider()
