from uuid import UUID
from typing import List, Optional
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import HTTPException
from app.models.tag import PrimaryTag, Industry
from app.models.post import Post
from sqlmodel import select

async def validate_slug_unique(session: AsyncSession, slug: str, exclude_post_id: Optional[UUID] = None):
    """Check if slug is unique"""
    result = await session.exec(select(Post).where(Post.slug == slug))
    existing = result.first()
    if existing and existing.id != exclude_post_id:
        raise HTTPException(status_code=400, detail="Slug already exists")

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