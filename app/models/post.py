# app/models/post.py
from sqlmodel import Field, SQLModel
from uuid import UUID, uuid4
from datetime import datetime, timezone
from typing import Optional


class Post(SQLModel, table=True):
    __tablename__ = "posts"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    title: str
    slug: str = Field(unique=True, index=True)
    primary_tag_id: UUID = Field(foreign_key="primary_tags.id")
    cover_image_url: Optional[str] = None
    description: Optional[str] = None
    content_markdown: str
    read_time_minutes: Optional[int] = None
    is_published: bool = Field(default=False)
    published_at: Optional[datetime] = None
    author_id: str
    updated_by: str
    is_archived: bool = Field(default=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))