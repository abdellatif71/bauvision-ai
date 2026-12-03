from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum, Float, ForeignKey, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import TranscriptStatus


class VoiceNote(Base):
    __tablename__ = "voice_notes"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    inspection_id: Mapped[UUID] = mapped_column(ForeignKey("inspections.id"), nullable=False)
    image_id: Mapped[UUID | None] = mapped_column(ForeignKey("images.id"), nullable=True)
    audio_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    duration_seconds: Mapped[float] = mapped_column(Float, nullable=False)
    transcript: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcript_status: Mapped[TranscriptStatus] = mapped_column(
        Enum(TranscriptStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
        default=TranscriptStatus.pending,
    )
    extraction_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    inspection = relationship("Inspection", back_populates="voice_notes")
    image = relationship("Image", back_populates="voice_notes")
