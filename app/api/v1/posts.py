# app/api/v1/posts.py
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel.ext.asyncio.session import AsyncSession
from uuid import UUID
from typing import Optional, List

from app.api.deps import get_db, get_current_user
from app.services.post_service import PostService
from app.schemas.post import PostCreate, PostUpdate, PostWithTagsResponse, PostActionRequest
from app.schemas.common import DataResponse, PaginatedResponse

router = APIRouter(prefix="/posts", tags=["posts"])

def get_post_service(session: AsyncSession = Depends(get_db)) -> PostService:
    return PostService(session)

VALID_SORT_FIELDS = ["created_at", "updated_at", "title", "read_time_minutes", "published_at"]

@router.get("", response_model=PaginatedResponse[PostWithTagsResponse])
async def get_all_posts(
    current_user: str = Depends(get_current_user),
    status: Optional[str] = Query(None),
    primary_tag_id: Optional[UUID] = Query(None),
    industry_ids: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: PostService = Depends(get_post_service)
):
    if sort_by not in VALID_SORT_FIELDS:
        raise HTTPException(400, f"Invalid sort field. Must be one of: {', '.join(VALID_SORT_FIELDS)}")

    parsed_industry_ids = None
    if industry_ids:
        try:
            parsed_industry_ids = [UUID(id.strip()) for id in industry_ids.split(',')]
        except ValueError:
            raise HTTPException(400, "Invalid industry_ids format")

    posts, total = await service.get_filtered(
        status, primary_tag_id, parsed_industry_ids, search, sort_by, sort_order, page, page_size
    )
    return PaginatedResponse(
        success=True,
        data=posts,
        total=total,
        page=page,
        page_size=page_size
    )

@router.get("/{post_id}", response_model=DataResponse[PostWithTagsResponse])
async def get_post(post_id: UUID, current_user: str = Depends(get_current_user), service: PostService = Depends(get_post_service)):
    post = await service.get_by_id(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return DataResponse(success=True, data=post)

@router.post("", response_model=DataResponse[PostWithTagsResponse], status_code=status.HTTP_201_CREATED)
async def create_post(data: PostCreate, current_user: str = Depends(get_current_user), service: PostService = Depends(get_post_service)):
    post = await service.create(data, data.username)
    return DataResponse(success=True, data=post, message="Post created")

@router.put("/{post_id}", response_model=DataResponse[PostWithTagsResponse])
async def update_post(post_id: UUID, data: PostUpdate, current_user: str = Depends(get_current_user), service: PostService = Depends(get_post_service)):
    post = await service.update(post_id, data, data.username)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return DataResponse(success=True, data=post, message="Post updated")

@router.post("/{post_id}/publish", response_model=DataResponse[PostWithTagsResponse])
async def publish_post(post_id: UUID, data: PostActionRequest, current_user: str = Depends(get_current_user), service: PostService = Depends(get_post_service)):
    post = await service.publish(post_id, data.username)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return DataResponse(success=True, data=post, message="Post published")

@router.post("/{post_id}/unpublish", response_model=DataResponse[PostWithTagsResponse])
async def unpublish_post(post_id: UUID, data: PostActionRequest, current_user: str = Depends(get_current_user), service: PostService = Depends(get_post_service)):
    post = await service.unpublish(post_id, data.username)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return DataResponse(success=True, data=post, message="Post unpublished")

@router.post("/{post_id}/archive", response_model=DataResponse[PostWithTagsResponse])
async def archive_post(post_id: UUID, data: PostActionRequest, current_user: str = Depends(get_current_user), service: PostService = Depends(get_post_service)):
    post = await service.archive(post_id, data.username)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return DataResponse(success=True, data=post, message="Post archived")

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(post_id: UUID, data: PostActionRequest, current_user: str = Depends(get_current_user), service: PostService = Depends(get_post_service)):
    success = await service.delete(post_id, data.username)
    if not success:
        raise HTTPException(status_code=404, detail="Post not found")

@router.get("/slug/{slug}", response_model=DataResponse[PostWithTagsResponse])
async def get_post_by_slug(
    slug: str,
    current_user: str = Depends(get_current_user),
    service: PostService = Depends(get_post_service)
):
    post = await service.get_by_slug(slug, admin=True)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return DataResponse(success=True, data=post)