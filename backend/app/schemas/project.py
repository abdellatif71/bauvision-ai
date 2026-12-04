from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ProjectBase(BaseModel):
    name: str
    client_name: str
    client_contact: str
    site_street: str
    site_zip: str
    site_city: str
    site_country: str
    inspection_date: date | None = None
    notes: str | None = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: str | None = None
    client_name: str | None = None
    client_contact: str | None = None
    site_street: str | None = None
    site_zip: str | None = None
    site_city: str | None = None
    site_country: str | None = None
    inspection_date: date | None = None
    notes: str | None = None


class ProjectRead(ProjectBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_by: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime
