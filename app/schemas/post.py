from pydantic import BaseModel, field_validator
from uuid import UUID
from datetime import datetime
from typing import Optional, List, Literal
import re

class PostBase(BaseModel):
    title: str
    primary_tag_id: UUID
    cover_image_url: Optional[str] = None
    description: Optional[str] = None
    content_markdown: str

    @field_validator('title')
    def validate_title(cls, v):
        if not v or not v.strip():
            raise ValueError('Title cannot be empty')
        return v

class PostCreate(PostBase):
    username: str
    industry_ids: List[UUID] = []

class PostUpdate(BaseModel):
    username: str
    title: Optional[str] = None
    primary_tag_id: Optional[UUID] = None
    cover_image_url: Optional[str] = None
    description: Optional[str] = None
    content_markdown: Optional[str] = None
    industry_ids: Optional[List[UUID]] = None

class PostResponse(PostBase):
    id: UUID
    slug: str
    title: str
    read_time_minutes: Optional[int]
    is_published: bool
    published_at: Optional[datetime]
    author_id: str
    updated_by: str
    is_archived: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class PostWithTagsResponse(PostResponse):
    industry_ids: List[UUID]

class PostFilterParams(BaseModel):
    status: Optional[Literal["draft", "published", "archived"]] = None
    sort_by: Optional[Literal["created_at", "updated_at", "title", "read_time"]] = "created_at"
    sort_order: Optional[Literal["asc", "desc"]] = "desc"
    page: int = 1
    page_size: int = 10

class PostActionRequest(BaseModel):
    username: str