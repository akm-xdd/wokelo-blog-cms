from app.repositories.base import BaseRepository
from app.models.tag import PrimaryTag, Industry
from sqlmodel import select
from typing import Optional, List, Tuple
from uuid import UUID
from sqlalchemy import func


class PrimaryTagRepository(BaseRepository[PrimaryTag]):
    async def get_by_slug(self, slug: str) -> Optional[PrimaryTag]:
        result = await self.session.exec(
            select(PrimaryTag).where(PrimaryTag.slug == slug)
        )
        return result.first()

    async def get_paginated(self, search: Optional[str], skip: int, limit: int) -> Tuple[List[PrimaryTag], int]:
        query = select(
            PrimaryTag,
            func.count().over().label('total_count')
        )

        if search:
            query = query.where(
                (PrimaryTag.name.icontains(search)) | (PrimaryTag.slug.icontains(search))
            )

        query = query.order_by(PrimaryTag.name).offset(skip).limit(limit)
        result = await self.session.exec(query)
        rows = list(result.all())

        if not rows:
            return [], 0

        tags = [row[0] for row in rows]
        total = rows[0][1]
        return tags, total


class IndustryRepository(BaseRepository[Industry]):
    async def get_by_slug(self, slug: str) -> Optional[Industry]:
        result = await self.session.exec(
            select(Industry).where(Industry.slug == slug)
        )
        return result.first()

    async def get_paginated(self, search: Optional[str], skip: int, limit: int) -> Tuple[List[Industry], int]:
        query = select(
            Industry,
            func.count().over().label('total_count')
        )

        if search:
            query = query.where(
                (Industry.name.icontains(search)) | (Industry.slug.icontains(search))
            )

        query = query.order_by(Industry.name).offset(skip).limit(limit)
        result = await self.session.exec(query)
        rows = list(result.all())

        if not rows:
            return [], 0

        industries = [row[0] for row in rows]
        total = rows[0][1]
        return industries, total