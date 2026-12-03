# BauVision AI – lokale Entwicklung (ohne Docker)

Phase-0-Fundament: FastAPI-Backend, SQLite, Vite-Frontend. Keine Produktiv-KI, keine Docker-Abhängigkeit.

## Voraussetzungen

- Python 3.11+ (getestet mit 3.12)
- Node.js 20+ und npm
- Git

## Backend starten

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Health-Check:

```bash
curl http://127.0.0.1:8000/api/v1/health
```

Erwartete Antwort:

```json
{"status":"ok","version":"0.1.0-phase0","provider_mode":"mock"}
```

Tests:

```bash
cd backend
source .venv/bin/activate
pytest
```

## Frontend starten

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Browser: [http://localhost:5173](http://localhost:5173)

Produktionsbuild:

```bash
cd frontend
npm run build
```

Das Dashboard ruft den Health-Endpunkt über `VITE_API_BASE_URL` auf (Standard: `http://127.0.0.1:8000`). Backend muss parallel laufen, sonst erscheint ein Fehlhinweis (keine Fake-Daten).

## Hinweise

- `AI_PROVIDER_MODE=mock` – Vision, Speech-to-Text und LLM sind Mock-Implementierungen, kein echtes Modell.
- `.env` nicht committen. Vorlagen: `backend/.env.example`, `frontend/.env.example`.
- SQLite-Datei `backend/bauvision.db` und `uploads/` sind gitignored.
