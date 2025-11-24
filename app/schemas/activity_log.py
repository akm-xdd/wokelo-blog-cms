# app/schemas/activity_log.py
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional


class ActivityLogResponse(BaseModel):
    id: UUID
    post_id: UUID
    performed_by: str
    action: str
    meta: Optional[dict]
    created_at: datetime

    class Config:
        from_attributes = True