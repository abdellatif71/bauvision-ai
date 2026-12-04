from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.auth import get_current_user
from app.db.session import get_db
from app.models.ai_job import AiJob
from app.models.project import Project
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate
from app.services.storage import StorageService

router = APIRouter()


@router.get('', response_model=list[ProjectRead])
def list_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Project]:
    return db.query(Project).filter(Project.user_id == current_user.id).order_by(Project.created_at.desc()).all()


@router.post('', response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Project:
    project = Project(**payload.model_dump(), created_by=current_user.id, user_id=current_user.id)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get('/{project_id}', response_model=ProjectRead)
def get_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Project:
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).one_or_none()
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Projekt nicht gefunden')
    return project


@router.patch('/{project_id}', response_model=ProjectRead)
def update_project(
    project_id: UUID,
    payload: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Project:
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).one_or_none()
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Projekt nicht gefunden')

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)

    db.commit()
    db.refresh(project)
    return project


@router.delete('/{project_id}')
def delete_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).one_or_none()
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Projekt nicht gefunden')

    storage = StorageService()

    for inspection in list(project.inspections):
        for voice_note in list(inspection.voice_notes):
            if voice_note.audio_path:
                storage.delete_file(voice_note.audio_path)
            db.delete(voice_note)

        for image in list(inspection.images):
            for defect in list(image.defects):
                db.delete(defect)
            db.query(AiJob).filter(AiJob.ref_table == 'images', AiJob.ref_id == image.id).delete()
            if image.file_path:
                storage.delete_file(image.file_path)
            db.delete(image)

        for report in list(inspection.reports):
            if report.pdf_path:
                storage.delete_file(report.pdf_path)
            db.delete(report)

    for report in list(project.reports):
        if report.pdf_path:
            storage.delete_file(report.pdf_path)
        db.delete(report)

    db.delete(project)
    db.commit()
    return {'message': 'Projekt gelöscht'}
