# 1. Node.js-Umgebung zum Bauen des Frontends
FROM node:20-alpine AS frontend-builder
WORKDIR /app
COPY frontend/package*.json ./frontend/
RUN cd frontend && npm install
COPY frontend/ ./frontend/
RUN cd frontend && npm run build

# 2. Python-Umgebung für das Backend
FROM python:3.12-slim
WORKDIR /app

# Installiere System-Abhängigkeiten (falls nötig für PDFs oder Bilder)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Kopiere die Backend-Dateien und installiere Abhängigkeiten
COPY backend/requirements.txt ./backend/
RUN pip install --no-cache-dir -r backend/requirements.txt

# Kopiere das gesamte Backend
COPY backend/ ./backend/

# Kopiere das gebaute Frontend vom ersten Schritt ins Backend
COPY --from=frontend-builder /app/frontend/dist ./backend/static/

# Setze das Arbeitsverzeichnis auf das Backend
WORKDIR /app/backend

# Exponiere den Port (Railway nutzt dynamisch $PORT, aber 8000 als Standard)
EXPOSE 8000

# Starte das Backend
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
