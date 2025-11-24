from uuid import UUID
from typing import Optional, List
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import delete
from app.repositories.tag import PrimaryTagRepository, IndustryRepository
from app.models.tag import PrimaryTag, Industry, PostIndustry
from app.schemas.tag import PrimaryTagCreate, IndustryCreate
from app.utils.slug import create_slug


class TagService:
    def __init__(self, session: AsyncSession):
        self.primary_repo = PrimaryTagRepository(session, PrimaryTag)
        self.industry_repo = IndustryRepository(session, Industry)
        self.session = session

    async def get_all_primary(self) -> List[PrimaryTag]:
        return await self.primary_repo.get_all()

    async def get_primary_by_id(self, tag_id: UUID) -> Optional[PrimaryTag]:
        return await self.primary_repo.get(tag_id)

    async def create_primary(self, data: PrimaryTagCreate) -> PrimaryTag:
        slug = create_slug(data.name)
        existing = await self.primary_repo.get_by_slug(slug)
        if existing:
            return existing
        tag = PrimaryTag(name=data.name, slug=slug)
        return await self.primary_repo.create(tag)

    async def update_primary(self, tag_id: UUID, data: PrimaryTagCreate) -> Optional[PrimaryTag]:
        tag = await self.primary_repo.get(tag_id)
        if not tag:
            return None

        new_slug = create_slug(data.name)
        if new_slug != tag.slug:
            existing = await self.primary_repo.get_by_slug(new_slug)
            if existing and existing.id != tag_id:
                raise ValueError("Slug already exists")
        tag.name = data.name
        tag.slug = new_slug
        return await self.primary_repo.update(tag)

    async def delete_primary_tag(self, tag_id: UUID) -> bool:
        return await self.primary_repo.delete(tag_id)

    async def get_primary_paginated(self, search: Optional[str], page: int, page_size: int):
        skip = (page - 1) * page_size
        return await self.primary_repo.get_paginated(search, skip, page_size)

    async def get_all_industries(self) -> List[Industry]:
        return await self.industry_repo.get_all()

    async def get_industry_by_id(self, industry_id: UUID) -> Optional[Industry]:
        return await self.industry_repo.get(industry_id)

    async def create_industry(self, data: IndustryCreate) -> Industry:
        slug = create_slug(data.name)
        existing = await self.industry_repo.get_by_slug(slug)
        if existing:
            return existing
        industry = Industry(name=data.name, slug=slug)
        return await self.industry_repo.create(industry)

    async def update_industry(self, industry_id: UUID, data: IndustryCreate) -> Optional[Industry]:
        industry = await self.industry_repo.get(industry_id)
        if not industry:
            return None

        new_slug = create_slug(data.name)
        if new_slug != industry.slug:
            existing = await self.industry_repo.get_by_slug(new_slug)
            if existing and existing.id != industry_id:
                raise ValueError("Slug already exists")

        industry.name = data.name
        industry.slug = new_slug
        return await self.industry_repo.update(industry)

    async def delete_industry(self, industry_id: UUID) -> bool:
        await self.session.exec(
            delete(PostIndustry).where(PostIndustry.industry_id == industry_id)
        )
        return await self.industry_repo.delete(industry_id)

    async def get_industries_paginated(self, search: Optional[str], page: int, page_size: int):
        skip = (page - 1) * page_size
        return await self.industry_repo.get_paginated(search, skip, page_size)