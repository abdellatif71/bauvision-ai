from uuid import UUID, uuid4

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    floor_id: Mapped[UUID] = mapped_column(ForeignKey("floors.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    floor = relationship("Floor", back_populates="rooms")
    images = relationship("Image", back_populates="room", cascade="all, delete-orphan")
    defects = relationship("Defect", back_populates="room", cascade="all, delete-orphan")
