from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    inspection_id: UUID
    room_id: UUID | None = None
    room_name: str | None = None
    description: str | None = None
    file_path: str
    original_filename: str
    mime_type: str
    size_bytes: int
    captured_at: datetime | None = None
    created_at: datetime
    ai_analysis_status: str
