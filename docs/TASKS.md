# Aufgaben

## Phase 0

- [x] Repository-Struktur (backend, frontend, docs)
- [x] FastAPI Health `GET /api/v1/health` inkl. `provider_mode`
- [x] SQLAlchemy-Modelle gemäß Schema
- [x] Alembic Initialmigration
- [x] Pydantic-Settings / `.env.example`
- [x] Vision/STT/LLM Interfaces + Mock-Implementierungen (`provider="mock"`)
- [x] Auth-Grundgerüst (JWT/Hashing, Login/Register 501)
- [x] pytest Health-Test
- [x] Vite + React + TS + Tailwind + PWA-Plugin
- [x] Deutsches Grundlayout, sieben Bereiche, mobile Bottom-Nav
- [x] Dashboard zeigt echten Health-Status
- [x] Dokumentation (Architektur, Roadmap, API, Changelog, Start ohne Docker)
- [x] `.gitignore` für `.env`, `*.db`, `uploads/`, `node_modules/`, `dist/`

## Phase 1 (offen)

- [ ] Registrierung und Login implementieren
- [ ] JWT-Schutz für API (außer Health)
- [ ] Frontend-Login ohne Fake-User
- [ ] Rollenmodell (z. B. inspector, reviewer, admin)

## Phase 2+ (offen)

- [ ] Projekt-CRUD
- [ ] Gebäude/Geschosse/Räume
- [ ] Inspektionen und Uploads
- [ ] Echte Provider hinter den Interfaces
- [ ] Mängel- und Bericht-Workflow
