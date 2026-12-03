# API-Dokumentation (Phase 0)

Basis-URL lokal: `http://127.0.0.1:8000`

OpenAPI (wenn Uvicorn läuft): `/docs`

## Implementiert

### `GET /api/v1/health`

Kein Auth.

Antwort `200`:

| Feld | Typ | Beschreibung |
|------|-----|----------------|
| status | string | immer `"ok"` wenn der Prozess läuft |
| version | string | `APP_VERSION` aus Settings |
| provider_mode | string | `AI_PROVIDER_MODE`, Phase 0: `"mock"` |

Beispiel:

```json
{"status":"ok","version":"0.1.0-phase0","provider_mode":"mock"}
```

## Auth-Grundgerüst (nicht implementiert)

### `POST /api/v1/auth/login`

Body: `{ "email": string, "password": string }`

Antwort: `501` – „Auth-Grundgerüst (Phase 0) — noch nicht implementiert“

### `POST /api/v1/auth/register`

Body: `{ "email": string, "password": string, "full_name": string }`

Antwort: `501` – noch nicht implementiert

## Noch nicht vorhanden

Router `projects` ist als leere Datei verdrahtet, **ohne** Endpunkte. Keine Uploads, keine Mängel, keine Reports, keine KI-Jobs.

## KI-Provider

Keine HTTP-Routen. Interne Interfaces:

- `VisionProvider.analyze_image`
- `SpeechToTextProvider.transcribe`
- `LLMProvider.complete`

Mock-Klassen setzen `provider = "mock"` und liefern explizit keine Fachdaten.
