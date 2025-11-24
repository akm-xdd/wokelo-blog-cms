# app/api/v1/tags.py
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.params import Query
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.exc import IntegrityError
from uuid import UUID
from typing import List, Optional

from app.api.deps import get_db, get_current_user
from app.services.tag_service import TagService
from app.schemas.tag import PrimaryTagCreate, PrimaryTagResponse, IndustryCreate, IndustryResponse
from app.schemas.common import DataResponse, PaginatedResponse


router = APIRouter(prefix="/tags", tags=["tags"])

# Primary Tags endpoints
@router.get("/primary", response_model=PaginatedResponse[PrimaryTagResponse])
async def get_primary_tags(
    current_user: str = Depends(get_current_user),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    session: AsyncSession = Depends(get_db)
):
    service = TagService(session)
    tags, total = await service.get_primary_paginated(search, page, page_size)
    return PaginatedResponse(success=True, data=tags, total=total, page=page, page_size=page_size)

@router.post("/primary", response_model=DataResponse[PrimaryTagResponse], status_code=status.HTTP_201_CREATED)
async def create_primary_tag(data: PrimaryTagCreate, current_user: str = Depends(get_current_user), session: AsyncSession = Depends(get_db)):
    try:
        service = TagService(session)
        tag = await service.create_primary(data)
        return DataResponse(success=True, data=tag, message="Primary tag created")
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=400, detail="Tag with this slug already exists")

@router.put("/primary/{tag_id}", response_model=DataResponse[PrimaryTagResponse])
async def update_primary_tag(tag_id: UUID, data: PrimaryTagCreate,current_user: str = Depends(get_current_user), session: AsyncSession = Depends(get_db)):
    try:
        service = TagService(session)
        tag = await service.update_primary(tag_id, data)
        if not tag:
            raise HTTPException(status_code=404, detail="Tag not found")
        return DataResponse(success=True, data=tag, message="Primary tag updated")
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Tag with this slug already exists")

@router.delete("/primary/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_primary_tag(tag_id: UUID, current_user: str = Depends(get_current_user), session: AsyncSession = Depends(get_db)):
    service = TagService(session)
    success = await service.delete_primary_tag(tag_id)
    if not success:
        raise HTTPException(status_code=404, detail="Tag not found")

# Industry endpoints
@router.get("/industries", response_model=PaginatedResponse[IndustryResponse])
async def get_industries(
    current_user: str = Depends(get_current_user),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    session: AsyncSession = Depends(get_db)
):
    service = TagService(session)
    industries, total = await service.get_industries_paginated(search, page, page_size)
    return PaginatedResponse(success=True, data=industries, total=total, page=page, page_size=page_size)

@router.post("/industries", response_model=DataResponse[IndustryResponse], status_code=status.HTTP_201_CREATED)
async def create_industry(data: IndustryCreate,current_user: str = Depends(get_current_user), session: AsyncSession = Depends(get_db)):
    try:
        service = TagService(session)
        industry = await service.create_industry(data)
        return DataResponse(success=True, data=industry, message="Industry created")
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=400, detail="Industry with this slug already exists")

@router.put("/industries/{industry_id}", response_model=DataResponse[IndustryResponse])
async def update_industry(industry_id: UUID, data: IndustryCreate, current_user: str = Depends(get_current_user), session: AsyncSession = Depends(get_db)):
    try:
        service = TagService(session)
        industry = await service.update_industry(industry_id, data)
        if not industry:
            raise HTTPException(status_code=404, detail="Industry not found")
        return DataResponse(success=True, data=industry, message="Industry updated")
    except IntegrityError:
        raise HTTPException(status_code=400, detail="Industry with this slug already exists")

@router.delete("/industries/{industry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_industry(industry_id: UUID, current_user: str = Depends(get_current_user), session: AsyncSession = Depends(get_db)):
    service = TagService(session)
    success = await service.delete_industry(industry_id)
    if not success:
        raise HTTPException(status_code=404, detail="Industry not found")