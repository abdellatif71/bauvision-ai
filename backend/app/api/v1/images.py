from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.v1.auth import get_current_user
from app.core.config import get_settings
from app.db.session import get_db
from app.models import AiJob, Building, Defect, Floor, Image, Inspection, Project, Room, User, VoiceNote
from app.models.enums import AiAnalysisStatus, AiJobStatus, AiJobType, DefectStatus, PrioritySuggestion, TranscriptStatus
from app.schemas.defect import AIAnalysisResult, DefectResponse, DefectReviewRequest, VoiceDefectConfirmRequest
from app.schemas.inspection import InspectionRead, ImageRead, RoomRead
from app.services.extraction import MockInspectionExtractionService
from app.services.providers import get_vision_provider, get_stt_provider
from app.services.storage import StorageService

router = APIRouter()


def _get_owned_project(project_id: UUID, current_user: User, db: Session) -> Project:
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).one_or_none()
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Projekt nicht gefunden')
    return project


def _get_owned_inspection(inspection_id: UUID, current_user: User, db: Session) -> Inspection:
    inspection = (
        db.query(Inspection)
        .join(Project, Inspection.project_id == Project.id)
        .filter(Inspection.id == inspection_id, Project.user_id == current_user.id)
        .one_or_none()
    )
    if inspection is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Inspektion nicht gefunden')
    return inspection


def _ensure_default_structure(project: Project, db: Session) -> tuple[Building, Floor]:
    building = db.query(Building).filter(Building.project_id == project.id).order_by(Building.name.asc()).first()
    if building is None:
        building = Building(project_id=project.id, name='Gebäude 1', description='Automatisch erstellt')
        db.add(building)
        db.flush()

    floor = db.query(Floor).filter(Floor.building_id == building.id).order_by(Floor.level_index.asc(), Floor.name.asc()).first()
    if floor is None:
        floor = Floor(building_id=building.id, name='Etage 1', level_index=1)
        db.add(floor)
        db.flush()

    return building, floor


def _get_owned_image(image_id: UUID, current_user: User, db: Session) -> Image:
    image = (
        db.query(Image)
        .join(Inspection, Image.inspection_id == Inspection.id)
        .join(Project, Inspection.project_id == Project.id)
        .filter(Image.id == image_id, Project.user_id == current_user.id)
        .one_or_none()
    )
    if image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Bild nicht gefunden')
    return image


@router.post('/projects/{project_id}/inspections', response_model=InspectionRead, status_code=status.HTTP_201_CREATED)
def create_inspection(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Inspection:
    project = _get_owned_project(project_id, current_user, db)
    inspection = Inspection(
        project_id=project.id,
        inspector_id=current_user.id,
        user_id=current_user.id,
        started_at=datetime.now(timezone.utc),
        status='in_progress',
        notes='Neue Inspektion gestartet',
    )
    db.add(inspection)
    db.commit()
    db.refresh(inspection)
    return inspection


@router.get('/projects/{project_id}/images', response_model=list[ImageRead])
def list_project_images(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Image]:
    _get_owned_project(project_id, current_user, db)
    return (
        db.query(Image)
        .join(Inspection, Image.inspection_id == Inspection.id)
        .join(Project, Inspection.project_id == Project.id)
        .filter(Project.id == project_id, Project.user_id == current_user.id)
        .order_by(Image.created_at.desc())
        .all()
    )


@router.get('/inspections/{inspection_id}', response_model=InspectionRead)
def get_inspection(
    inspection_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Inspection:
    inspection = _get_owned_inspection(inspection_id, current_user, db)
    inspection.images = db.query(Image).filter(Image.inspection_id == inspection.id, Image.user_id == current_user.id).order_by(Image.created_at.desc()).all()
    return inspection


@router.post('/inspections/{inspection_id}/rooms', response_model=RoomRead, status_code=status.HTTP_201_CREATED)
def create_room_for_inspection(
    inspection_id: UUID,
    name: str = Form(...),
    description: str | None = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Room:
    inspection = _get_owned_inspection(inspection_id, current_user, db)
    project = inspection.project
    _, floor = _ensure_default_structure(project, db)
    room_name = name.strip() or 'Raum 1'
    room = db.query(Room).filter(Room.floor_id == floor.id, Room.name == room_name).one_or_none()
    if room is None:
        room = Room(floor_id=floor.id, name=room_name, description=description)
        db.add(room)
        db.commit()
        db.refresh(room)
    return room


@router.post('/inspections/{inspection_id}/images', response_model=ImageRead, status_code=status.HTTP_201_CREATED)
def upload_image(
    inspection_id: UUID,
    file: UploadFile = File(...),
    room_id: UUID | None = Form(default=None),
    room_name: str | None = Form(default=None),
    description: str | None = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Image:
    inspection = _get_owned_inspection(inspection_id, current_user, db)
    if file.filename is None or not file.filename.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Dateiname fehlt')

    room = None
    if room_id is not None:
        room = (
            db.query(Room)
            .join(Floor, Room.floor_id == Floor.id)
            .join(Building, Floor.building_id == Building.id)
            .filter(Room.id == room_id, Building.project_id == inspection.project_id)
            .one_or_none()
        )
    elif room_name:
        _, floor = _ensure_default_structure(inspection.project, db)
        room_name_value = room_name.strip() or 'Raum 1'
        room = db.query(Room).filter(Room.floor_id == floor.id, Room.name == room_name_value).one_or_none()
        if room is None:
            room = Room(floor_id=floor.id, name=room_name_value, description=description or 'Erstellt über Bild-Upload')
            db.add(room)
            db.flush()

    storage = StorageService()
    saved_path = storage.save_upload(file)
    image = Image(
        inspection_id=inspection.id,
        room_id=room.id if room else None,
        room_name=room.name if room else (room_name.strip() if room_name else None),
        description=description,
        file_path=str(saved_path),
        original_filename=file.filename,
        mime_type=file.content_type or 'application/octet-stream',
        size_bytes=saved_path.stat().st_size,
        captured_at=datetime.now(timezone.utc),
        user_id=current_user.id,
    )
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


def _create_ai_analysis_job(image: Image, result: dict, db: Session, provider_name: str) -> AiJob:
    job = AiJob(
        job_type=AiJobType.image_analysis,
        ref_table='images',
        ref_id=image.id,
        provider=provider_name,
        status=AiJobStatus.done,
        request_meta={
            'image_id': str(image.id),
            'room_name': image.room_name,
            'inspection_id': str(image.inspection_id),
        },
        response_meta=result,
        started_at=datetime.now(timezone.utc),
        finished_at=datetime.now(timezone.utc),
    )
    db.add(job)
    db.flush()
    return job


def _store_analysis_result(image: Image, result: dict, db: Session, provider_name: str) -> dict:
    if not isinstance(result, dict):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail='KI-Analyse lieferte kein gültiges Ergebnis')

    _create_ai_analysis_job(image, result, db, provider_name)
    image.ai_analysis_status = AiAnalysisStatus.done
    db.add(image)
    db.commit()
    db.refresh(image)
    return result


@router.post('/images/{image_id}/analyze', response_model=AIAnalysisResult)
@router.post('/images/{image_id}/ai-analysis', response_model=AIAnalysisResult)
def analyze_image_ai(
    image_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    image = _get_owned_image(image_id, current_user, db)
    try:
        provider = get_vision_provider()
        result = provider.analyze_image(
            image.file_path,
            context={'room_name': image.room_name, 'inspection_id': str(image.inspection_id)},
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Groq-Bildanalyse fehlgeschlagen: {exc}",
        ) from exc
    return _store_analysis_result(image, result, db, provider.provider)


@router.get('/images/{image_id}/analysis', response_model=AIAnalysisResult)
def get_image_analysis(
    image_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    image = _get_owned_image(image_id, current_user, db)
    job = (
        db.query(AiJob)
        .filter(
            AiJob.ref_table == 'images',
            AiJob.ref_id == image.id,
            AiJob.job_type == AiJobType.image_analysis,
        )
        .order_by(AiJob.finished_at.desc().nullslast())
        .first()
    )
    if job is None or not isinstance(job.response_meta, dict):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Keine Analyse für dieses Bild gefunden')
    return job.response_meta


@router.post('/images/{image_id}/confirm-defect', response_model=DefectResponse, status_code=status.HTTP_201_CREATED)
@router.post('/images/{image_id}/defects/review', response_model=DefectResponse, status_code=status.HTTP_201_CREATED)
def review_image_defect(
    image_id: UUID,
    review: DefectReviewRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Defect:
    image = _get_owned_image(image_id, current_user, db)

    if review.accepted is not True or review.observation is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Ein Defekt muss bestätigt und mit einer Beobachtung übergeben werden')

    observation = review.observation
    category = observation.category.strip() or 'Sonstiges'
    description = observation.description.strip() or 'Mangel aus Bildanalyse bestätigt.'
    visible_features = observation.visible_features or []
    feature_text = '; '.join(visible_features) if visible_features else 'Keine sichtbaren Merkmale dokumentiert.'
    priority = PrioritySuggestion.medium if observation.confidence >= 0.75 else PrioritySuggestion.low

    defect = Defect(
        project_id=image.inspection.project_id,
        user_id=current_user.id,
        building_id=None,
        room_id=image.room_id,
        image_id=image.id,
        category=category,
        title=f'{category} erkannt',
        description=description,
        visible_features=feature_text,
        priority_suggestion=priority,
        further_investigation_required=bool(observation.requires_physical_inspection),
        status=DefectStatus.bestaetigt,
        ai_generated=True,
        ai_confidence=Decimal(str(max(0.0, min(1.0, observation.confidence)))),
        ai_uncertainty_note=observation.uncertainty_note,
        inspector_confirmed=True,
        confirmed_at=datetime.now(timezone.utc),
        confirmed_by=current_user.id,
    )
    db.add(defect)
    db.commit()
    db.refresh(defect)
    return defect


@router.get('/projects/{project_id}/defects', response_model=list[DefectResponse])
def list_project_defects(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Defect]:
    _get_owned_project(project_id, current_user, db)
    return (
        db.query(Defect)
        .filter(Defect.project_id == project_id, Defect.user_id == current_user.id)
        .order_by(Defect.created_at.desc())
        .all()
    )


def _serialize_voice_note(voice_note: VoiceNote) -> dict:
    return {
        "id": str(voice_note.id),
        "image_id": str(voice_note.image_id) if voice_note.image_id else None,
        "inspection_id": str(voice_note.inspection_id),
        "audio_path": voice_note.audio_path,
        "duration_seconds": voice_note.duration_seconds,
        "transcript": voice_note.transcript,
        "transcript_status": voice_note.transcript_status.value if hasattr(voice_note.transcript_status, 'value') else voice_note.transcript_status,
        "extraction_json": voice_note.extraction_json,
        "created_at": voice_note.created_at.isoformat() if voice_note.created_at else None,
    }


@router.post('/images/{image_id}/voice-note')
def create_voice_note(
    image_id: UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    image = _get_owned_image(image_id, current_user, db)
    if file.filename is None or not file.filename.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Dateiname der Audiodatei fehlt')

    upload_root = Path(get_settings().UPLOAD_PATH).resolve()
    audio_dir = upload_root / 'audio'
    audio_dir.mkdir(parents=True, exist_ok=True)

    suffix = Path(file.filename).suffix.lower() or '.bin'
    stored_name = f'{uuid4()}{suffix}'
    target_path = audio_dir / stored_name

    with target_path.open('wb') as handle:
        while True:
            chunk = file.file.read(1024 * 1024)
            if not chunk:
                break
            handle.write(chunk)

    audio_bytes = target_path.read_bytes()
    transcript = get_stt_provider().transcribe(audio_bytes, language='de')
    extraction = MockInspectionExtractionService().extract(transcript)

    voice_note = VoiceNote(
        inspection_id=image.inspection_id,
        image_id=image.id,
        audio_path=str(target_path),
        duration_seconds=max(1.0, round(len(audio_bytes) / 16000, 2)),
        transcript=transcript,
        transcript_status=TranscriptStatus.done,
        extraction_json=extraction,
    )
    db.add(voice_note)
    db.commit()
    db.refresh(voice_note)
    return _serialize_voice_note(voice_note)


@router.get('/images/{image_id}/voice-notes')
def list_voice_notes(
    image_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    image = _get_owned_image(image_id, current_user, db)
    notes = (
        db.query(VoiceNote)
        .filter(VoiceNote.image_id == image.id)
        .order_by(VoiceNote.created_at.desc())
        .all()
    )
    return [_serialize_voice_note(note) for note in notes]


@router.post('/voice-notes/{voice_note_id}/confirm-defect', response_model=DefectResponse, status_code=status.HTTP_201_CREATED)
def confirm_voice_note_defect(
    voice_note_id: UUID,
    payload: VoiceDefectConfirmRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Defect:
    voice_note = (
        db.query(VoiceNote)
        .join(Image, VoiceNote.image_id == Image.id)
        .join(Inspection, Image.inspection_id == Inspection.id)
        .join(Project, Inspection.project_id == Project.id)
        .filter(VoiceNote.id == voice_note_id, Project.user_id == current_user.id)
        .one_or_none()
    )
    if voice_note is None or voice_note.image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Sprachnotiz nicht gefunden')

    extraction_payload: dict = {
        'bauteil': payload.bauteil,
        'raum_bereich': payload.raum_bereich,
        'schadensart': payload.schadensart,
        'beschreibung': payload.beschreibung,
        'sichtbare_merkmale': payload.sichtbare_merkmale,
        'geschätzte_abmessungen': payload.geschätzte_abmessungen,
        'dringlichkeit': payload.dringlichkeit,
        'weitere_untersuchungen': payload.weitere_untersuchungen,
    }
    voice_note.extraction_json = extraction_payload
    db.add(voice_note)

    category = (payload.schadensart or 'Sonstiges').strip() or 'Sonstiges'
    description = (payload.beschreibung or 'Mangel aus Sprachnotiz bestätigt.').strip() or 'Mangel aus Sprachnotiz bestätigt.'
    visible_features = payload.sichtbare_merkmale or ['Sprachnotiz']
    priority_map = {
        'niedrig': PrioritySuggestion.low,
        'mittel': PrioritySuggestion.medium,
        'hoch': PrioritySuggestion.high,
        'dringend': PrioritySuggestion.urgent,
        'urgent': PrioritySuggestion.urgent,
    }

    defect = Defect(
        project_id=voice_note.image.inspection.project_id,
        user_id=current_user.id,
        building_id=None,
        room_id=voice_note.image.room_id,
        image_id=voice_note.image_id,
        category=category,
        title=f'{category} erkannt',
        description=description,
        visible_features='; '.join(visible_features),
        estimated_dimensions=payload.geschätzte_abmessungen,
        priority_suggestion=priority_map.get(str(payload.dringlichkeit).lower(), PrioritySuggestion.medium),
        further_investigation_required=bool(payload.weitere_untersuchungen),
        status=DefectStatus.bestaetigt,
        ai_generated=True,
        ai_confidence=Decimal('0.9'),
        ai_uncertainty_note='Mock-Extraktion aus Sprachnotiz, vom Nutzer geprüft und bestätigt.',
        inspector_confirmed=True,
        confirmed_at=datetime.now(timezone.utc),
        confirmed_by=current_user.id,
    )
    db.add(defect)
    db.commit()
    db.refresh(defect)
    return defect


@router.get('/images/{image_id}', response_model=ImageRead)
def get_image(
    image_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Image:
    image = (
        db.query(Image)
        .join(Inspection, Image.inspection_id == Inspection.id)
        .join(Project, Inspection.project_id == Project.id)
        .filter(Image.id == image_id, Project.user_id == current_user.id)
        .one_or_none()
    )
    if image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Bild nicht gefunden')
    return image


@router.get('/images/{image_id}/file')
def get_image_file(
    image_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    image = (
        db.query(Image)
        .join(Inspection, Image.inspection_id == Inspection.id)
        .join(Project, Inspection.project_id == Project.id)
        .filter(Image.id == image_id, Project.user_id == current_user.id)
        .one_or_none()
    )
    if image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Bild nicht gefunden')
    if not image.file_path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Datei nicht vorhanden')
    file_path = image.file_path
    return FileResponse(path=file_path, media_type=image.mime_type or 'application/octet-stream')


@router.delete('/images/{image_id}')
def delete_image(
    image_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    image = (
        db.query(Image)
        .join(Inspection, Image.inspection_id == Inspection.id)
        .join(Project, Inspection.project_id == Project.id)
        .filter(Image.id == image_id, Project.user_id == current_user.id)
        .one_or_none()
    )
    if image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Bild nicht gefunden')

    storage = StorageService()

    for voice_note in list(image.voice_notes):
        if voice_note.audio_path:
            storage.delete_file(voice_note.audio_path)
        db.delete(voice_note)

    for defect in list(image.defects):
        db.delete(defect)

    db.query(AiJob).filter(AiJob.ref_table == 'images', AiJob.ref_id == image.id).delete()

    if image.file_path:
        storage.delete_file(image.file_path)

    db.delete(image)
    db.commit()
    return {'message': 'Bild gelöscht'}
