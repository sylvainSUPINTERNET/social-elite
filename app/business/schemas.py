from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BusinessRead(BaseModel):
    """What the API returns for a business."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    logo_url: str | None
    country: str | None
    created_at: datetime
    updated_at: datetime
