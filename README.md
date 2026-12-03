# BauVision AI

BauVision AI ist ein lokales MVP für die digitale Bauabnahme und Mängeldokumentation. Die Anwendung unterstützt den Sachverständigen bei der Erstellung, Verwaltung und Auswertung von Objekt- und Inspektionsdaten – inklusive Foto-Uploads, Mängelverwaltung, Sprachnotizen, PDF-Berichten und einfacher Projektübersicht.

## Überblick

Die Plattform ist für die Nutzung im Team bzw. im Einzelbetrieb konzipiert und deckt den typischen Arbeitsablauf ab:

- Projekte und Baustellen anlegen
- Inspektionen starten
- Bilder aus der Baustelle dokumentieren
- Mängel mit KI-Hinweisen und manueller Freigabe erfassen
- Sprachnotizen aufnehmen und in strukturierte Mängel extrahieren
- PDF-Berichte für Kunden oder interne Ablage erzeugen
- Einstellungen, Abmeldung und sichere lokale Datenverwaltung nutzen

## Aktueller Status

Der MVP ist funktionsfähig und für lokale Demo- und Entwicklungsnutzung bereit. Die KI läuft aktuell im Mock-Modus. Das bedeutet: Es werden keine echten Fotos, Audiodaten oder Texte an externe Anbieter gesendet. Die Erkennung und Extraktion erfolgt lokal in der Anwendung als Entwicklungs- und Demo-Logik.

## Voraussetzungen

- Python 3.12
- Node.js 20+
- npm
- Git

## Backend starten

1. In das Backend-Verzeichnis wechseln:

```bash
cd backend
```

2. Virtuelle Umgebung erstellen und aktivieren:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Abhängigkeiten installieren:

```bash
pip install -r requirements.txt
```

4. Umgebungsdatei anlegen:

```bash
cp .env.example .env
```

5. Datenbank initialisieren:

```bash
alembic upgrade head
```

6. Backend starten:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

7. Gesundheitstest:

```bash
curl http://127.0.0.1:8000/api/v1/health
```

Erwartete Antwort:

```json
{"status":"ok","version":"1.0.0-mvp","provider_mode":"mock"}
```

## Frontend starten

1. In das Frontend-Verzeichnis wechseln:

```bash
cd frontend
```

2. Abhängigkeiten installieren:

```bash
npm install
```

3. Entwicklungsserver starten:

```bash
npm run dev -- --host 0.0.0.0
```

4. Die Anwendung im Browser öffnen:

- Standard-URL: http://localhost:5173
- Falls der Port belegt ist, prüft Vite den nächsten freien Port automatisch.

## Login

Standard-Zugang für die lokale Demo:

- E-Mail: admin@bauvision.de
- Passwort: admin123

Nach dem Login gelangt man auf das Dashboard und kann direkt mit dem Projekt- und Inspektionsfluss beginnen.

## Typischer Arbeitsablauf

1. Projekt anlegen
2. Neue Inspektion starten
3. Bild hochladen oder aus der Kamera aufnehmen
4. Mängel analysieren lassen
5. Mängel prüfen und bestätigen
6. Bericht generieren und im Browser ansehen
7. Abmelden oder weiterarbeiten an anderen Projekten

## Wichtiger Hinweis zu KI und Datenschutz

Aktuell läuft die KI im Mock-Modus. Das heißt:

- Es werden keine echten Fotos an externe APIs gesendet.
- Es werden keine echten Sprachdaten an externe Dienste übertragen.
- Die Verarbeitung ist für lokale Entwicklung, Demo und Funktionsvalidierung vorgesehen.

Für den produktiven Betrieb folgt die Anbindung echter KI-Provider gemäß den Anforderungen des Kunden und der Datensicherheitsrichtlinien.

## Tests und Validierung

Backend-Tests ausführen:

```bash
cd backend
source .venv/bin/activate
pytest -q
```

Frontend-Production-Build prüfen:

```bash
cd frontend
npm run build
```

## Weitere Dokumentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/DEVELOPMENT_ROADMAP.md](docs/DEVELOPMENT_ROADMAP.md)
- [docs/TASKS.md](docs/TASKS.md)
- [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)
- [docs/HANDOVER.md](docs/HANDOVER.md)

## Ansprechpartner / Übergabe

Projekt: BauVision AI
Ziel: lokale, kundenfreundliche Dokumentation für Bauabnahmen, Mängelmanagement und PDF-Auswertung

Diese Version dient als MVP-Übergabe für die fachliche Prüfung und als Grundlage für die nächste Produktphase mit echter KI-Integration.
