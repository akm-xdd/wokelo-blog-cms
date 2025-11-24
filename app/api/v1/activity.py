# app/api/v1/activity.py
from fastapi import APIRouter, Depends, Query
from sqlmodel.ext.asyncio.session import AsyncSession
from uuid import UUID
from typing import Optional

from app.api.deps import get_db
from app.repositories.activity_log import ActivityLogRepository
from app.models.activity_log import PostActivityLog
from app.schemas.activity_log import ActivityLogResponse
from app.schemas.common import DataResponse, PaginatedResponse

router = APIRouter(prefix="/activity", tags=["activity"])


@router.get("/posts/{post_id}", response_model=PaginatedResponse[ActivityLogResponse])
async def get_post_activity(
        post_id: UUID,
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=100),
        session: AsyncSession = Depends(get_db)
):
    repo = ActivityLogRepository(session, PostActivityLog)
    skip = (page - 1) * page_size
    logs, total = await repo.get_by_post_paginated(post_id, skip, page_size)
    return PaginatedResponse(success=True, data=logs, total=total, page=page, page_size=page_size)


@router.get("", response_model=PaginatedResponse[ActivityLogResponse])
async def get_all_activity(
        user_id: Optional[UUID] = Query(None),
        action: Optional[str] = Query(None),
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=100),
        session: AsyncSession = Depends(get_db)
):
    repo = ActivityLogRepository(session, PostActivityLog)
    skip = (page - 1) * page_size

    if user_id:
        logs, total = await repo.get_logs_by_user_paginated(user_id, skip, page_size)
    elif action:
        logs, total = await repo.get_logs_by_action_paginated(action, skip, page_size)
    else:
        logs, total = await repo.get_all_logs_paginated(skip, page_size)

    return PaginatedResponse(success=True, data=logs, total=total, page=page, page_size=page_size)