from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import app.models  # Register all SQLAlchemy models before create_all
from app.api.v1 import api_router
from app.core.config import get_settings
from app.db.base import Base
from app.db.seed import seed_default_users
from app.db.session import SessionLocal, engine

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="BauVision AI – lokale Bauabnahme und Mängeldokumentation mit mock-basierter KI für Entwicklung und Demo.",
)

cors_origins = list(dict.fromkeys([
    *settings.cors_origin_list,
    "https://bauvision-ai-production.up.railway.app",
]))
# Ein explizites '*' ist mit Credential-Unterstützung unsicher und wird ignoriert.
cors_origins = [origin for origin in cors_origins if origin != "*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"
BACKEND_STATIC = PROJECT_ROOT / "backend" / "static"
STATIC_DIR = BACKEND_STATIC if BACKEND_STATIC.is_dir() else FRONTEND_DIST


class SPAStaticFiles(StaticFiles):
    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        if response.status_code == 404:
            if path.startswith("api/"):
                return response
            index_file = Path(self.directory) / "index.html"
            if index_file.is_file():
                return FileResponse(index_file)
        return response


if STATIC_DIR.is_dir():
    app.mount("/", SPAStaticFiles(directory=str(STATIC_DIR), html=True), name="frontend")


def _ensure_user_ownership_columns() -> None:
    """Add ownership columns for databases created before the tenant migration."""
    from sqlalchemy import inspect, text

    inspector = inspect(engine)

    with engine.begin() as connection:
        for table_name in ("projects", "inspections", "images", "defects", "reports"):
            if table_name not in inspector.get_table_names():
                continue
            columns = {column["name"] for column in inspector.get_columns(table_name)}
            if "user_id" not in columns:
                connection.execute(text(f"ALTER TABLE {table_name} ADD COLUMN user_id UUID"))

        connection.execute(text("UPDATE projects SET user_id = created_by WHERE user_id IS NULL"))
        connection.execute(text("""
            UPDATE inspections
            SET user_id = (
                SELECT projects.created_by FROM projects WHERE projects.id = inspections.project_id
            )
            WHERE user_id IS NULL
        """))
        connection.execute(text("""
            UPDATE images
            SET user_id = (
                SELECT projects.created_by
                FROM inspections JOIN projects ON projects.id = inspections.project_id
                WHERE inspections.id = images.inspection_id
            )
            WHERE user_id IS NULL
        """))
        connection.execute(text("""
            UPDATE defects
            SET user_id = (
                SELECT projects.created_by FROM projects WHERE projects.id = defects.project_id
            )
            WHERE user_id IS NULL
        """))
        connection.execute(text("""
            UPDATE reports
            SET user_id = (
                SELECT projects.created_by FROM projects WHERE projects.id = reports.project_id
            )
            WHERE user_id IS NULL
        """))


@app.on_event("startup")
def initialize_database() -> None:
    Base.metadata.create_all(bind=engine)
    _ensure_user_ownership_columns()
    db = SessionLocal()
    try:
        seed_default_users(db)
    finally:
        db.close()
