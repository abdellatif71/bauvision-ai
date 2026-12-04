from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import DefectStatus, PrioritySuggestion


class Defect(Base):
    __tablename__ = "defects"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    building_id: Mapped[UUID | None] = mapped_column(ForeignKey("buildings.id"), nullable=True)
    room_id: Mapped[UUID | None] = mapped_column(ForeignKey("rooms.id"), nullable=True)
    image_id: Mapped[UUID | None] = mapped_column(ForeignKey("images.id"), nullable=True)
    category: Mapped[str] = mapped_column(String(128), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    visible_features: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_dimensions: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority_suggestion: Mapped[PrioritySuggestion | None] = mapped_column(
        Enum(
            PrioritySuggestion,
            native_enum=False,
            values_callable=lambda x: [e.value for e in x],
        ),
        nullable=True,
    )
    further_investigation_required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[DefectStatus] = mapped_column(
        Enum(DefectStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
        default=DefectStatus.neu,
    )
    ai_generated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    ai_confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    ai_uncertainty_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    inspector_confirmed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    confirmed_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    project = relationship("Project", back_populates="defects")
    building = relationship("Building", back_populates="defects")
    room = relationship("Room", back_populates="defects")
    image = relationship("Image", back_populates="defects")
    confirmed_by_user = relationship("User", back_populates="confirmed_defects", foreign_keys="[Defect.confirmed_by]")
