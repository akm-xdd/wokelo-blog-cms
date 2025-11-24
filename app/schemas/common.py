# app/schemas/common.py
from typing import Generic, TypeVar, Optional, Any, Dict
from pydantic import BaseModel

T = TypeVar("T")

class ResponseBase(BaseModel):
    success: bool
    message: Optional[str] = None
    meta: Optional[dict] = None

class DataResponse(ResponseBase, Generic[T]):
    data: T

class ErrorResponse(ResponseBase):
    error: str
    details: Optional[dict] = None

class PaginatedResponse(DataResponse[list[T]], Generic[T]):
    total: int
    page: int
    page_size: int


