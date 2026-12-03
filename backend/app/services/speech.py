from __future__ import annotations

from io import BytesIO
from pathlib import Path

from groq import Groq

from app.core.config import get_settings
from app.services.interfaces import SpeechToTextProvider


class MockSpeechToTextProvider(SpeechToTextProvider):
    """Mock-Speech-to-Text: liefert realistische deutsche Notizen für Tests und Demo-Workflows."""

    provider = "mock"

    def transcribe(self, audio_bytes: bytes | str | None, language: str = "de") -> str:
        if isinstance(audio_bytes, str) and audio_bytes.strip():
            text = audio_bytes.strip()
            if "feucht" in text.lower() or "nasse" in text.lower():
                return (
                    "Hier ist eine feuchte Stelle an der Außenwand neben dem Fenster. "
                    "Die Fläche ist deutlich nass und die Wand wirkt verfärbt."
                )
            if "riss" in text.lower():
                return (
                    "Hier ist ein Riss an der Außenwand neben dem Fenster. "
                    "Er ist ungefähr vierzig Zentimeter lang und vertikal."
                )
            return (
                "Hier ist eine sichtbare Beschädigung an der Außenwand. "
                "Der Bereich ist etwa vierzig Zentimeter lang und deutlich erkennbar."
            )

        if isinstance(audio_bytes, (bytes, bytearray)) and len(audio_bytes) > 0:
            if b"feucht" in audio_bytes.lower() or b"nasse" in audio_bytes.lower():
                return (
                    "Hier ist eine feuchte Stelle an der Außenwand neben dem Fenster. "
                    "Die Fläche ist deutlich nass und die Wand wirkt verfärbt."
                )
            return (
                "Hier ist ein Riss an der Außenwand neben dem Fenster. "
                "Er ist ungefähr vierzig Zentimeter lang und vertikal."
            )

        return (
            "Hier ist ein Riss an der Außenwand neben dem Fenster. "
            "Er ist ungefähr vierzig Zentimeter lang und vertikal."
        )


class GroqSpeechToTextProvider(SpeechToTextProvider):
    """Echte Spracherkennung über Groq Whisper."""

    provider = "groq"

    def __init__(self) -> None:
        settings = get_settings()
        if not settings.GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY ist nicht gesetzt")
        self._client = Groq(api_key=settings.GROQ_API_KEY)
        self._model = settings.GROQ_STT_MODEL

    def transcribe(self, audio_source: str | bytes | None, language: str = "de") -> str:
        if isinstance(audio_source, str):
            path = Path(audio_source)
            if not path.is_file():
                raise FileNotFoundError(f"Audiodatei nicht gefunden: {audio_source}")
            file_payload = (path.name, path.read_bytes())
        elif isinstance(audio_source, (bytes, bytearray)):
            if not audio_source:
                raise ValueError("Leere Audiodaten")
            file_payload = ("annotation.webm", bytes(audio_source))
        else:
            raise ValueError("Keine Audiodaten für die Transkription")

        transcription = self._client.audio.transcriptions.create(
            model=self._model,
            file=file_payload,
            language=language,
            response_format="text",
        )
        if hasattr(transcription, "text"):
            return str(transcription.text).strip()
        return str(transcription).strip()
