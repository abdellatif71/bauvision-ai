from fastapi import APIRouter

from app.api.v1 import auth, health, images, projects, reports

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(images.router, tags=["images"])
api_router.include_router(reports.router, tags=["reports"])
