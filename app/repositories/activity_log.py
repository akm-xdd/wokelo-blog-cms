# app/repositories/activity_log.py
from app.repositories.base import BaseRepository
from app.models.activity_log import PostActivityLog
from sqlmodel import select
from uuid import UUID
from typing import Optional, List, Tuple
from sqlalchemy import func


class ActivityLogRepository(BaseRepository[PostActivityLog]):
    async def get_by_post(self, post_id: UUID) -> List[PostActivityLog]:
        result = await self.session.exec(
            select(PostActivityLog)
            .where(PostActivityLog.post_id == post_id)
            .order_by(PostActivityLog.created_at.desc())
        )
        return list(result.all())

    async def get_all_logs(self) -> List[PostActivityLog]:
        result = await self.session.exec(
            select(PostActivityLog).order_by(PostActivityLog.created_at.desc())
        )
        return list(result.all())

    async def get_logs_by_user(self, user_id: str) -> List[PostActivityLog]:
        result = await self.session.exec(
            select(PostActivityLog)
            .where(PostActivityLog.performed_by == user_id)
            .order_by(PostActivityLog.created_at.desc())
        )
        return list(result.all())

    async def get_logs_by_action(self, action: str) -> List[PostActivityLog]:
        result = await self.session.exec(
            select(PostActivityLog)
            .where(PostActivityLog.action == action)
            .order_by(PostActivityLog.created_at.desc())
        )
        return list(result.all())

    async def log(self, post_id: UUID, performed_by: str, action: str,
                  meta: Optional[dict] = None) -> PostActivityLog:
        log_entry = PostActivityLog(
            post_id=post_id,
            performed_by=performed_by,
            action=action,
            meta=meta
        )
        return await self.create(log_entry)

    async def get_by_post_paginated(self, post_id: UUID, skip: int, limit: int) -> Tuple[List[PostActivityLog], int]:
        query = select(PostActivityLog).where(PostActivityLog.post_id == post_id).order_by(
            PostActivityLog.created_at.desc())
        count_query = select(func.count()).select_from(query.subquery())
        total = (await self.session.exec(count_query)).one()
        result = await self.session.exec(query.offset(skip).limit(limit))
        return list(result.all()), total

    async def get_all_logs_paginated(self, skip: int, limit: int) -> Tuple[List[PostActivityLog], int]:
        query = select(PostActivityLog).order_by(PostActivityLog.created_at.desc())
        count_query = select(func.count()).select_from(query.subquery())
        total = (await self.session.exec(count_query)).one()
        result = await self.session.exec(query.offset(skip).limit(limit))
        return list(result.all()), total

    async def get_logs_by_user_paginated(self, user_id: str, skip: int, limit: int) -> Tuple[
        List[PostActivityLog], int]:
        query = select(PostActivityLog).where(PostActivityLog.performed_by == user_id).order_by(
            PostActivityLog.created_at.desc())
        count_query = select(func.count()).select_from(query.subquery())
        total = (await self.session.exec(count_query)).one()
        result = await self.session.exec(query.offset(skip).limit(limit))
        return list(result.all()), total

    async def get_logs_by_action_paginated(self, action: str, skip: int, limit: int) -> Tuple[
        List[PostActivityLog], int]:
        query = select(PostActivityLog).where(PostActivityLog.action == action).order_by(
            PostActivityLog.created_at.desc())
        count_query = select(func.count()).select_from(query.subquery())
        total = (await self.session.exec(count_query)).one()
        result = await self.session.exec(query.offset(skip).limit(limit))
        return list(result.all()), total