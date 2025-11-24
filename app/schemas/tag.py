from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class PrimaryTagBase(BaseModel):
    name: str
    slug: str

class PrimaryTagCreate(BaseModel):
    name: str

class PrimaryTagResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    created_at: datetime

    class Config:
        from_attributes = True

class IndustryBase(BaseModel):
    name: str

class IndustryCreate(BaseModel):
    name: str

class IndustryResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    created_at: datetime

    class Config:
        from_attributes = True