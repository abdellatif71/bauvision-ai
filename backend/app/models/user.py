from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    projects = relationship("Project", back_populates="creator", foreign_keys="[Project.created_by]")
    inspections = relationship("Inspection", back_populates="inspector", foreign_keys="[Inspection.inspector_id]")
    confirmed_defects = relationship("Defect", back_populates="confirmed_by_user", foreign_keys="[Defect.confirmed_by]")
    approved_reports = relationship("Report", back_populates="approver", foreign_keys="[Report.approved_by]")
    audit_entries = relationship("AuditLog", back_populates="user")
