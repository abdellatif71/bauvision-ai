from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    version: str
    provider_mode: str
