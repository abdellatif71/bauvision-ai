from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.v1.auth import get_current_user
from app.db.session import get_db
from app.models import Defect, Project, Report, User
from app.models.enums import ReportStatus
from app.services.reports import ReportGenerationService

router = APIRouter()


def _get_owned_project(project_id: UUID, current_user: User, db: Session) -> Project:
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).one_or_none()
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Projekt nicht gefunden')
    return project


def _serialize_report(report: Report) -> dict:
    return {
        'id': str(report.id),
        'project_id': str(report.project_id),
        'inspection_id': str(report.inspection_id) if report.inspection_id else None,
        'title': report.title,
        'status': report.status.value if hasattr(report.status, 'value') else report.status,
        'pdf_path': report.pdf_path,
        'generated_at': report.generated_at.isoformat() if report.generated_at else None,
        'created_at': report.created_at.isoformat() if report.created_at else None,
        'updated_at': report.updated_at.isoformat() if report.updated_at else None,
    }


@router.get('/projects/{project_id}/reports')
def list_project_reports(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    _get_owned_project(project_id, current_user, db)
    reports = (
        db.query(Report)
        .filter(Report.project_id == project_id, Report.user_id == current_user.id)
        .order_by(Report.generated_at.desc().nullslast(), Report.created_at.desc())
        .all()
    )
    return [_serialize_report(report) for report in reports]


@router.post('/projects/{project_id}/reports', status_code=status.HTTP_201_CREATED)
def create_project_report(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    project = _get_owned_project(project_id, current_user, db)
    defects = (
        db.query(Defect)
        .filter(Defect.project_id == project.id, Defect.user_id == current_user.id, Defect.inspector_confirmed.is_(True))
        .order_by(Defect.confirmed_at.desc().nullslast(), Defect.created_at.desc())
        .all()
    )

    pdf_path = ReportGenerationService().generate(project, defects, title=f'Baustellenbericht {project.name}')

    report = Report(
        project_id=project.id,
        user_id=current_user.id,
        inspection_id=None,
        title=f'Baustellenbericht {project.name}',
        status=ReportStatus.exported,
        pdf_path=str(pdf_path),
        generated_at=datetime.now(timezone.utc),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return _serialize_report(report)


@router.get('/reports/{report_id}/preview')
def preview_report(
    report_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    report = (
        db.query(Report)
        .join(Project, Report.project_id == Project.id)
        .filter(Report.id == report_id, Project.user_id == current_user.id)
        .one_or_none()
    )
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Bericht nicht gefunden')
    if not report.pdf_path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='PDF-Datei fehlt')

    target_path = Path(report.pdf_path)
    if not target_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='PDF-Datei nicht vorhanden')

    pdf_bytes = target_path.read_bytes()
    filename = f'{report.title}.pdf'
    return Response(
        content=pdf_bytes,
        media_type='application/pdf',
        headers={'Content-Disposition': f'inline; filename="{filename}"'},
    )


@router.get('/reports/{report_id}/download')
def download_report(
    report_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    report = (
        db.query(Report)
        .join(Project, Report.project_id == Project.id)
        .filter(Report.id == report_id, Project.user_id == current_user.id)
        .one_or_none()
    )
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Bericht nicht gefunden')
    if not report.pdf_path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='PDF-Datei fehlt')
    target_path = Path(report.pdf_path)
    if not target_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='PDF-Datei nicht vorhanden')
    return FileResponse(path=str(target_path), media_type='application/pdf', filename=f'{report.title}.pdf')
