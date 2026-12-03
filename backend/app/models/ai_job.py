from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import AiJobStatus, AiJobType


class AiJob(Base):
    __tablename__ = "ai_jobs"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    job_type: Mapped[AiJobType] = mapped_column(
        Enum(AiJobType, native_enum=False, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
    )
    ref_table: Mapped[str] = mapped_column(String(64), nullable=False)
    ref_id: Mapped[UUID] = mapped_column(nullable=False)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[AiJobStatus] = mapped_column(
        Enum(AiJobStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
        default=AiJobStatus.queued,
    )
    request_meta: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    response_meta: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    tokens_used: Mapped[int | None] = mapped_column(Integer, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
