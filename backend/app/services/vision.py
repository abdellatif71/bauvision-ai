import base64
import json
import mimetypes
import re
from pathlib import Path
from typing import Any

from groq import Groq

from app.core.config import get_settings
from app.services.interfaces import VisionProvider


class MockVisionProvider(VisionProvider):
    """Mock-Implementierung für KI-Bildanalysen im Phase-3-Workflow."""

    provider = "mock"

    def analyze_image(self, file_path: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        room_name = (context or {}).get("room_name") or "Raum"
        normalized_name = room_name.lower()

        if "kueche" in normalized_name or "küche" in normalized_name:
            primary = {
                "category": "Feuchtigkeit",
                "description": "Feuchte Stelle an der Wand unterhalb der Arbeitsfläche.",
                "visible_features": ["nasse Fläche", "hellere Verfärbung", "ca. 20 cm"],
                "confidence": 0.88,
                "uncertainty_note": "Ursache und Ausmaß der Feuchtigkeit können nur vor Ort verifiziert werden.",
                "requires_physical_inspection": True,
            }
            secondary = {
                "category": "Riss",
                "description": "Kleine Risslinie an der Kantenverbindung zwischen Wand und Boden.",
                "visible_features": ["linienförmig", "fein", "ca. 10 cm"],
                "confidence": 0.74,
                "uncertainty_note": "Mögliche Ausbreitung kann aus dem Bild nicht sicher bewertet werden.",
                "requires_physical_inspection": True,
            }
        elif "eingang" in normalized_name or "fassade" in normalized_name or "außen" in normalized_name:
            primary = {
                "category": "Riss",
                "description": "Vertikaler Riss im Eingangsbereich der Außenwand.",
                "visible_features": ["linienförmig", "vertikal", "ca. 30 cm"],
                "confidence": 0.9,
                "uncertainty_note": "Tiefe und statische Relevanz können aus dem Foto nicht abschließend bestimmt werden.",
                "requires_physical_inspection": True,
            }
            secondary = {
                "category": "Spaltung",
                "description": "Oberflächliche Spaltung an der Kantenmörtelzone.",
                "visible_features": ["abgehoben", "rau", "randnah"],
                "confidence": 0.69,
                "uncertainty_note": "Die genaue Ursache ist aus dem Bild nicht vollständig erkennbar.",
                "requires_physical_inspection": True,
            }
        else:
            primary = {
                "category": "Riss",
                "description": "Vertikaler Riss in der sichtbaren Wandfläche.",
                "visible_features": ["linienförmig", "ca. 25 cm", "vertikal"],
                "confidence": 0.84,
                "uncertainty_note": "Tiefe und Ursache können aus dem Foto nicht abschließend bestimmt werden.",
                "requires_physical_inspection": True,
            }
            secondary = {
                "category": "Feuchtigkeit",
                "description": "Möglicher Feuchteschaden in der unteren Wandzone.",
                "visible_features": ["nasse Stelle", "verfärbt", "oberflächlich"],
                "confidence": 0.77,
                "uncertainty_note": "Aufnahmequalität und Lichtverhältnisse lassen keine genaue Bewertung zu.",
                "requires_physical_inspection": True,
            }

        observations = [primary, secondary]
        if file_path and "dry" in file_path.lower():
            observations = [primary]

        return {
            "observations": observations,
            "image_quality_note": "Gute Ausleuchtung und ausreichende Fokuslage für eine erste Bewertung.",
            "disclaimer": "Automatische Bildanalyse – keine statische Bewertung.",
        }


class GroqVisionProvider(VisionProvider):
    """Echte Groq-Bildanalyse über ein Vision-Modell."""

    provider = "groq"

    def __init__(self) -> None:
        settings = get_settings()
        if not settings.GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY ist nicht gesetzt")
        self._client = Groq(api_key=settings.GROQ_API_KEY)
        self._model = settings.GROQ_VISION_MODEL.strip()
        if not self._model:
            raise RuntimeError(
                "GROQ_VISION_MODEL ist nicht konfiguriert. "
                "Setze ein unterstütztes Groq-Vision-Modell oder verwende AI_PROVIDER_MODE=mock."
            )

        text_only_models = {
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "openai/gpt-oss-safeguard-20b",
        }
        if self._model in text_only_models:
            raise RuntimeError(
                f"Das Modell '{self._model}' ist ein Groq-Textmodell und unterstützt keine Bildanalyse. "
                "Setze GROQ_VISION_MODEL auf ein verfügbares Groq-Vision-Modell "
                "oder verwende AI_PROVIDER_MODE=mock."
            )

    def analyze_image(self, file_path: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"Bilddatei nicht gefunden: {file_path}")

        image_bytes = path.read_bytes()
        mime_type = mimetypes.guess_type(path.name)[0] or "image/jpeg"
        image_base64 = base64.b64encode(image_bytes).decode("ascii")
        room_name = (context or {}).get("room_name") or "nicht angegeben"

        prompt = """Du bist ein Experte für sichtbare Gebäudeschäden. Analysiere ausschließlich das bereitgestellte Bild.
Antworte ausschließlich mit einem gültigen JSON-Objekt in genau dieser Struktur:
{
  "observations": [
    {
      "category": "Riss | Feuchtigkeit | Spaltung | Sonstiges",
      "description": "deutsche Beschreibung",
      "visible_features": ["Merkmal 1", "Merkmal 2"],
      "confidence": 0.0,
      "uncertainty_note": "deutsche Unsicherheitsangabe",
      "requires_physical_inspection": true
    }
  ],
  "image_quality_note": "deutsche Qualitätsbewertung",
  "disclaimer": "Automatische Bildanalyse – keine statische Bewertung."
}
Wenn kein Schaden erkennbar ist, gib eine leere observations-Liste zurück. Keine statische oder konstruktive Sicherheitsbewertung.
Raum/Bereich: """ + str(room_name)

        try:
            completion = self._client.chat.completions.create(
                model=self._model,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{image_base64}"}},
                    ],
                }],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_completion_tokens=800,
            )
        except Exception as exc:
            status_code = getattr(exc, "status_code", None)
            if status_code == 429:
                raise RuntimeError("Groq-Ratenlimit erreicht. Bitte später erneut versuchen.") from exc
            message = str(exc).lower()
            if status_code in {400, 404} or "model" in message or "image" in message:
                raise RuntimeError(
                    f"Groq-Bildanalyse mit Modell '{self._model}' fehlgeschlagen. "
                    "Das Modell muss Bildanalyse unterstützen oder der Upload ist ungültig."
                ) from exc
            raise RuntimeError(f"Groq-Bildanalyse fehlgeschlagen: {exc}") from exc

        content = completion.choices[0].message.content or "{}"
        return self._parse_result(content)

    @staticmethod
    def _parse_result(content: str) -> dict[str, Any]:
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip(), flags=re.IGNORECASE)
        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
            if not match:
                raise RuntimeError("Groq lieferte keine JSON-Bildanalyse")
            result = json.loads(match.group(0))

        if not isinstance(result, dict):
            raise RuntimeError("Groq-Bildanalyse hat kein gültiges Objekt geliefert")
        result.setdefault("observations", [])
        result.setdefault("image_quality_note", "Bildqualität konnte nicht bewertet werden.")
        result.setdefault("disclaimer", "Automatische Bildanalyse – keine statische Bewertung.")
        return result
