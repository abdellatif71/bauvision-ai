# Architektur – BauVision AI (Phase 0)

## Zweck

BauVision AI soll Prüfer bei Bauabnahmen unterstützen: Projekte, Gebäude/Räume, Fotos, Sprachnotizen, Mängel und Berichte. Phase 0 liefert nur das technische Fundament. Es gibt keine Fach-Workflows und keine echte KI.

## Übersicht

```
Browser (Vite/React, PWA-fähig)
        |
        | HTTP (CORS, localhost:5173)
        v
FastAPI  /api/v1
        |
        +-- Health (implementiert)
        +-- Auth (501 – Grundgerüst)
        +-- SQLAlchemy Modelle + SQLite
        +-- MockVision / MockSTT / MockLLM  (provider="mock")
```

## Backend

- **App:** `backend/app/main.py`, Prefix `/api/v1`
- **Settings:** Pydantic-Settings aus `.env` (`DATABASE_URL`, `JWT_SECRET`, `AI_PROVIDER_MODE`, `UPLOAD_PATH`)
- **Persistenz:** SQLAlchemy 2.x Modelle, Alembic-Migration `28d1d3864550_initial_schema`
- **Sicherheit:** Passwort-Hashing und JWT-Hilfsfunktionen in `core/security.py`; Login/Register antworten mit HTTP 501
- **KI:** Interfaces in `services/interfaces.py`, Mock-Klassen mit `provider = "mock"`. Factory erlaubt in Phase 0 nur `AI_PROVIDER_MODE=mock`

## Datenmodell (kurz)

Hierarchie: `users` → `projects` → `buildings` → `floors` → `rooms`.

Inspektionen hängen am Projekt; Bilder und Sprachnotizen an der Inspektion; Mängel am Projekt (optional Gebäude/Raum/Bild). `ai_jobs` und `audit_log` sind vorbereitet, aber ohne Laufzeit-Jobs.

## Frontend

- Layout mit sieben Bereichen (deutsch)
- Desktop: Seitenleiste; kleine Screens: untere Navigation
- `lib/api.ts` liest `VITE_API_BASE_URL`
- Dashboard zeigt den echten Health-Status, sonst einen Fehler – keine erfundenen Daten

## Bewusste Grenzen Phase 0

- Keine CRUD-APIs für Projekte, Mängel, Uploads
- Keine Docker-Compose, kein Postgres im Default
- Keine echten AI-Provider-Keys im Code
