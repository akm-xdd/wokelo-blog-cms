# app/models/tag.py
from sqlmodel import Field, SQLModel, Column
from sqlalchemy import TIMESTAMP
from uuid import UUID, uuid4
from datetime import datetime, UTC

class PrimaryTag(SQLModel, table=True):
    __tablename__ = "primary_tags"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(unique=True)
    slug: str = Field(unique=True, index=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(TIMESTAMP(timezone=True), nullable=False)
    )


class Industry(SQLModel, table=True):
    __tablename__ = "industries"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(unique=True)
    slug: str = Field(unique=True, index=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(TIMESTAMP(timezone=True), nullable=False)
    )


class PostIndustry(SQLModel, table=True):
    __tablename__ = "post_industries"

    post_id: UUID = Field(foreign_key="posts.id", primary_key=True)
    industry_id: UUID = Field(foreign_key="industries.id", primary_key=True)