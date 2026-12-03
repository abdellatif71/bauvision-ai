from abc import ABC, abstractmethod
from typing import Any


class VisionProvider(ABC):
    provider: str

    @abstractmethod
    def analyze_image(self, file_path: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        raise NotImplementedError


class SpeechToTextProvider(ABC):
    provider: str

    @abstractmethod
    def transcribe(self, audio_source: str | bytes | None, language: str = "de") -> str:
        raise NotImplementedError


class LLMProvider(ABC):
    provider: str

    @abstractmethod
    def complete(self, prompt: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        raise NotImplementedError
