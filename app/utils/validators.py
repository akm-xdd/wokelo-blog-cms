from uuid import UUID
from typing import List, Optional
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import HTTPException
from app.models.tag import PrimaryTag, Industry
from sqlmodel import select


async def get_unique_slug(session: AsyncSession, base_slug: str) -> str:
    """Generate unique slug by appending random string if needed"""
    from app.models.post import Post
    from app.utils.slug import get_random_string

    slug = base_slug
    while True:
        result = await session.exec(select(Post).where(Post.slug == slug))
        if not result.first():
            return slug
        slug = f"{base_slug}-{get_random_string()}"

async def validate_tags_exist(session: AsyncSession, primary_tag_id: UUID):
    """Verify primary tag exists"""
    primary = await session.get(PrimaryTag, primary_tag_id)
    if not primary:
        raise HTTPException(status_code=404, detail="Primary tag not found")

async def validate_industries_exist(session, industry_ids: List[UUID]):
    result = await session.exec(
        select(Industry).where(Industry.id.in_(industry_ids))
    )
    found = {industry.id for industry in result.all()}
    missing = set(industry_ids) - found
    if missing:
        raise HTTPException(400, f"Industries not found: {missing}")