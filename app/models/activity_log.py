# app/models/activity_log.py
from sqlmodel import Field, SQLModel, JSON, Column
from sqlalchemy import TIMESTAMP
from uuid import UUID, uuid4
from datetime import datetime, UTC
from typing import Optional


class PostActivityLog(SQLModel, table=True):
    __tablename__ = "post_activity_logs"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    post_id: UUID = Field(foreign_key="posts.id", index=True)
    performed_by: str
    action: str
    meta: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(TIMESTAMP(timezone=True), nullable=False)
    )
