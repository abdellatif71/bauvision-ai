from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    client_name: Mapped[str] = mapped_column(String(255), nullable=False)
    client_contact: Mapped[str] = mapped_column(String(255), nullable=False)
    site_street: Mapped[str] = mapped_column(String(255), nullable=False)
    site_zip: Mapped[str] = mapped_column(String(32), nullable=False)
    site_city: Mapped[str] = mapped_column(String(128), nullable=False)
    site_country: Mapped[str] = mapped_column(String(128), nullable=False)
    inspection_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    creator = relationship("User", back_populates="projects", foreign_keys="[Project.created_by]")
    buildings = relationship(
        "Building",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    inspections = relationship(
        "Inspection",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    defects = relationship(
        "Defect",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    reports = relationship(
        "Report",
        back_populates="project",
        cascade="all, delete-orphan",
    )
