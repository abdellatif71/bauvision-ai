# BauVision AI – Copilot Instructions

## Architektur
- Monorepo: `/backend` (Python/FastAPI) und `/frontend` (React/TypeScript/Vite).
- Datenbank: SQLite für lokale Entwicklung, SQLAlchemy 2.x, Alembic für Migrationen.
- Authentifizierung: JWT (Bearer Token), Passwort-Hashing mit bcrypt.

## Regeln für Copilot
- **Backend:** Python-Code mit Typ-Hints schreiben. Pydantic für Schemas nutzen. Keine Secrets im Code.
- **Frontend:** Tailwind CSS für Styling nutzen. Deutsche UI-Texte. Mobile-First.
- **Tests:** Jedes neue Backend-Feature braucht einen `pytest`-Test. Änderungen am Frontend müssen mit `npm run build` baubar sein.
- **KI:** Der Provider-Modus ist aktuell `mock`. Echte KI-Integration folgt später. KI-Antworten müssen immer als KI-generiert markiert werden.

## Befehle
- Backend testen: `cd backend && source .venv/bin/activate && pytest -v`
- Backend starten: `cd backend && source .venv/bin/activate && uvicorn app.main:app --reload`
- Frontend bauen: `cd frontend && npm run build`
- Frontend starten: `cd frontend && npm run dev`