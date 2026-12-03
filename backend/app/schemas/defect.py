from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AIObservation(BaseModel):
    category: str
    description: str
    visible_features: list[str] = Field(default_factory=list)
    confidence: float = 0.0
    uncertainty_note: str | None = None
    requires_physical_inspection: bool = True


class AIAnalysisResult(BaseModel):
    observations: list[AIObservation]
    image_quality_note: str | None = None
    disclaimer: str | None = None


class DefectReviewRequest(BaseModel):
    accepted: bool = True
    observation: AIObservation | None = None


class VoiceDefectConfirmRequest(BaseModel):
    bauteil: str | None = None
    raum_bereich: str | None = None
    schadensart: str | None = None
    beschreibung: str | None = None
    sichtbare_merkmale: list[str] = Field(default_factory=list)
    geschätzte_abmessungen: str | None = None
    dringlichkeit: Literal["niedrig", "mittel", "hoch", "dringend", "urgent"] | str = "mittel"
    weitere_untersuchungen: bool = False


class DefectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    building_id: UUID | None = None
    room_id: UUID | None = None
    image_id: UUID | None = None
    category: str
    title: str
    description: str
    visible_features: list[str] = Field(default_factory=list)
    priority_suggestion: str | None = None
    further_investigation_required: bool = False
    status: str
    ai_generated: bool = False
    ai_confidence: float | None = None
    ai_uncertainty_note: str | None = None
    inspector_confirmed: bool = False
    confirmed_at: datetime | None = None
    confirmed_by: UUID | None = None
    created_at: datetime
    updated_at: datetime

    @field_validator("visible_features", mode="before")
    @classmethod
    def parse_visible_features(cls, value):
        if value is None:
            return []
        if isinstance(value, str):
            return [part.strip() for part in value.split(";") if part.strip()]
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return [str(value)]

    @classmethod
    def from_orm(cls, obj: object) -> "DefectResponse":
        visible_features = []
        if getattr(obj, "visible_features", None):
            raw = obj.visible_features
            if isinstance(raw, str):
                visible_features = [part.strip() for part in raw.split(";") if part.strip()]
            elif isinstance(raw, list):
                visible_features = raw
        payload = {
            "id": obj.id,
            "project_id": obj.project_id,
            "building_id": obj.building_id,
            "room_id": obj.room_id,
            "image_id": obj.image_id,
            "category": obj.category,
            "title": obj.title,
            "description": obj.description,
            "visible_features": visible_features,
            "priority_suggestion": obj.priority_suggestion.value if getattr(obj, "priority_suggestion", None) else None,
            "further_investigation_required": obj.further_investigation_required,
            "status": obj.status.value if getattr(obj, "status", None) else obj.status,
            "ai_generated": obj.ai_generated,
            "ai_confidence": float(obj.ai_confidence) if getattr(obj, "ai_confidence", None) is not None else None,
            "ai_uncertainty_note": obj.ai_uncertainty_note,
            "inspector_confirmed": obj.inspector_confirmed,
            "confirmed_at": obj.confirmed_at,
            "confirmed_by": obj.confirmed_by,
            "created_at": obj.created_at,
            "updated_at": obj.updated_at,
        }
        return cls(**payload)
