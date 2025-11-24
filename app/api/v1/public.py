from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel.ext.asyncio.session import AsyncSession
from uuid import UUID
from typing import Optional

from app.api.deps import get_db
from app.services.post_service import PostService
from app.schemas.post import PostWithTagsResponse
from app.schemas.common import DataResponse, PaginatedResponse

router = APIRouter(prefix="/public/posts", tags=["public"])

@router.get("", response_model=PaginatedResponse[PostWithTagsResponse])
async def get_published_posts(
    primary_tag: Optional[str] = Query(None),
    secondary_tag: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    session: AsyncSession = Depends(get_db)
):
    service = PostService(session)
    posts, total = await service.get_published_filtered(
        primary_tag, secondary_tag, search, page, page_size
    )
    return PaginatedResponse(
        success=True,
        data=posts,
        total=total,
        page=page,
        page_size=page_size
    )

@router.get("/{slug}", response_model=DataResponse[PostWithTagsResponse])
async def get_post_by_slug(slug: str, session: AsyncSession = Depends(get_db)):
    service = PostService(session)
    post = await service.get_by_slug(slug)
    if not post or not post.is_published:
        raise HTTPException(status_code=404, detail="Post not found")
    return DataResponse(success=True, data=post)