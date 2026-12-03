from __future__ import annotations


class MockInspectionExtractionService:
    """Mock-Extraktionsservice für strukturierte Mängeldaten aus einem gesprochenen Text."""

    def extract(self, transcript: str) -> dict[str, object]:
        text = (transcript or "").strip()
        lowered = text.lower()

        if "feucht" in lowered or "nasse" in lowered or "wasser" in lowered:
            return {
                "bauteil": "Außenwand",
                "raum_bereich": "Erdgeschoss, neben Fenster",
                "schadensart": "Feuchtigkeit",
                "beschreibung": "Feuchte Stelle an der Außenwand, deutlich nass und verfärbt.",
                "sichtbare_merkmale": ["nass", "verfärbt", "randnah"],
                "geschätzte_abmessungen": "ca. 40 cm",
                "dringlichkeit": "hoch",
                "weitere_untersuchungen": True,
            }

        return {
            "bauteil": "Außenwand",
            "raum_bereich": "Erdgeschoss, neben Fenster",
            "schadensart": "Riss",
            "beschreibung": "Vertikaler Riss, ca. 40 cm lang.",
            "sichtbare_merkmale": ["vertikal", "linienförmig"],
            "geschätzte_abmessungen": "40 cm",
            "dringlichkeit": "mittel",
            "weitere_untersuchungen": True,
        }
