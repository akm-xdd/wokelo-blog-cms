# app/repositories/post.py
from app.repositories.base import BaseRepository
from app.models.post import Post
from sqlmodel import select
from sqlalchemy import func
from typing import Optional, List, Tuple

from app.utils.time import utc_now
from uuid import UUID


class PostRepository(BaseRepository[Post]):
    async def get_by_slug(self, slug: str) -> Optional[Post]:
        result = await self.session.exec(
            select(Post).where(Post.slug == slug)
        )
        return result.first()

    async def get_published(self) -> List[Post]:
        result = await self.session.exec(
            select(Post)
            .where(Post.is_published == True)
            .where(Post.published_at != None)
            .where(Post.published_at <= utc_now())
            .order_by(Post.published_at.desc())
        )
        return list(result.all())

    async def get_filtered(
            self,
            status: Optional[str] = None,
            primary_tag_id: Optional[str] = None,
            industry_ids: Optional[List[str]] = None,
            search: Optional[str] = None,
            sort_by: str = "created_at",
            sort_order: str = "desc",
            skip: int = 0,
            limit: int = 10
    ) -> Tuple[List[Post], int]:
        from app.models.tag import PostIndustry

        query = select(
            Post,
            func.count().over().label('total_count')
        )

        if status == "draft":
            query = query.where(Post.is_published == False, Post.is_archived == False)
        elif status == "published":
            query = query.where(Post.is_published == True)
        elif status == "archived":
            query = query.where(Post.is_archived == True)

        if primary_tag_id:
            query = query.where(Post.primary_tag_id == UUID(primary_tag_id))

        # Convert strings back to UUIDs for SQLAlchemy
        if industry_ids and len(industry_ids) > 0:
            uuid_list = [UUID(id_str) for id_str in industry_ids]
            query = query.join(PostIndustry).where(PostIndustry.industry_id.in_(uuid_list))

        if search:
            query = query.where(
                (Post.title.icontains(search)) | (Post.description.icontains(search))
            )

        sort_col = getattr(Post, sort_by)
        if sort_order == "desc":
            query = query.order_by(sort_col.desc())
        else:
            query = query.order_by(sort_col.asc())

        query = query.distinct().offset(skip).limit(limit)

        result = await self.session.exec(query)
        rows = list(result.all())

        if not rows:
            return [], 0

        posts = [row[0] for row in rows]
        total = rows[0][1]
        return posts, total

    async def get_published_filtered(
            self,
            primary_tag_slug: Optional[str] = None,
            industry_slug: Optional[str] = None,
            search: Optional[str] = None,
            sort_by: str = "published_at",
            sort_order: str = "desc",
            skip: int = 0,
            limit: int = 10
    ) -> Tuple[List[Post], int]:
        from app.models.tag import PostIndustry, PrimaryTag, Industry

        query = select(
            Post,
            func.count().over().label('total_count')
        ).where(
            Post.is_published == True,
            Post.published_at != None,
            Post.published_at <= utc_now(),
        )

        if primary_tag_slug:
            query = query.join(PrimaryTag, Post.primary_tag_id == PrimaryTag.id).where(
                PrimaryTag.slug == primary_tag_slug
            )

        if industry_slug:
            query = query.join(PostIndustry).join(
                Industry, PostIndustry.industry_id == Industry.id
            ).where(Industry.slug == industry_slug)

        if search:
            query = query.where(
                (Post.title.icontains(search)) | (Post.description.icontains(search))
            )

        # Sorting
        sort_col = getattr(Post, sort_by)
        if sort_order == "desc":
            query = query.order_by(sort_col.desc())
        else:
            query = query.order_by(sort_col.asc())

        query = query.offset(skip).limit(limit)

        result = await self.session.exec(query)
        rows = list(result.all())

        if not rows:
            return [], 0

        posts = [row[0] for row in rows]
        total = rows[0][1]
        return posts, total