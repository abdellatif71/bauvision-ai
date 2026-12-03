# Entwicklungs-Roadmap

## Phase 0 – Foundation (aktuell)

Technisch startbares Repo: Backend-Health, DB-Modelle + Migration, Mock-KI-Interfaces, Frontend-Layout, Doku, lokale Startanleitung ohne Docker.

## Phase 1 – Auth und Benutzer

Echte Registrierung/Login (JWT), Rollen, geschützte Routen, Audit bei Auth-Ereignissen.

## Phase 2 – Projekte und Objektstruktur

CRUD für Projekte, Gebäude, Geschosse, Räume. Frontend-Listen und Formulare mit echten Daten.

## Phase 3 – Inspektionen und Medien

Inspektionen starten/abschließen, Foto-Upload, GPS-Metadaten, Sprachnotizen-Upload. Dateispeicher unter `UPLOAD_PATH`.

## Phase 4 – KI-Pipeline (weiterhin austauschbare Provider)

Jobs in `ai_jobs`: Bildanalyse, Transkription, Extraktion. Zuerst Mock, dann echte Provider hinter denselben Interfaces. Unsicherheiten und `ai_generated` sichtbar halten.

## Phase 5 – Mängelworkflow

Mängel aus KI-Vorschlägen und manuell, Statusmaschine, Prüfer-Bestätigung, keine stillen Auto-Freigaben.

## Phase 6 – Berichte

Entwurf, Review, Freigabe, PDF-Export. Nachvollziehbarkeit (wer hat wann bestätigt).

## Phase 7 – Härtung und Betrieb

Postgres, Backup, Rechte, Observability, PWA offline für Feldarbeit, Sicherheitsreview.
