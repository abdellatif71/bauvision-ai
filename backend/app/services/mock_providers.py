from typing import Any

from app.services.interfaces import LLMProvider
from app.services.speech import MockSpeechToTextProvider
from app.services.vision import MockVisionProvider


class MockLLMProvider(LLMProvider):
    """Development mock provider used to simulate AI-assisted structural extraction."""

    provider = "mock"

    def complete(self, prompt: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "mock": True,
            "prompt_chars": len(prompt),
            "text": None,
            "note": "MockLLMProvider — lokale Entwicklungs-Umgebung mit simulierter KI-Auswertung.",
        }
