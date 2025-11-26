# app/services/post_service.py
from uuid import UUID
from typing import Optional, List, Tuple
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select, delete

from app.models.activity_log import PostActivityLog
from app.repositories.post import PostRepository
from app.repositories.activity_log import ActivityLogRepository
from app.models.post import Post
from app.models.tag import PostIndustry
from app.schemas.post import PostCreate, PostUpdate, PostWithTagsResponse
from app.utils.markdown import calculate_read_time
from app.utils.time import utc_now
from app.utils.validators import get_unique_slug, validate_tags_exist, validate_industries_exist
from app.utils.slug import create_slug, get_random_string


class PostService:
    def __init__(self, session: AsyncSession):
        self.post_repo = PostRepository(session, Post)
        self.activity_repo = ActivityLogRepository(session, PostActivityLog)
        self.session = session

    async def _enrich_with_tags(self, posts: List[Post]) -> List[PostWithTagsResponse]:
        if not posts:
            return []

        post_ids = [post.id for post in posts]
        result = await self.session.exec(
            select(PostIndustry.post_id, PostIndustry.industry_id)
            .where(PostIndustry.post_id.in_(post_ids))
        )

        industry_map = {}
        for post_id, industry_id in result.all():
            industry_map.setdefault(post_id, []).append(industry_id)

        return [
            PostWithTagsResponse(**post.model_dump(), industry_ids=industry_map.get(post.id, []))
            for post in posts
        ]

    async def get_all(self):
        posts = await self.post_repo.get_all()
        return await self._enrich_with_tags(posts)

    async def get_filtered(
            self,
            status: Optional[str] = None,
            primary_tag_id: Optional[UUID] = None,
            industry_ids: Optional[List[UUID]] = None,
            search: Optional[str] = None,
            sort_by: str = "created_at",
            sort_order: str = "desc",
            page: int = 1,
            page_size: int = 10
    ) -> Tuple[List[PostWithTagsResponse], int]:
        skip = (page - 1) * page_size

        industry_id_strs = None
        if industry_ids:
            industry_id_strs = [str(id) for id in industry_ids]

        posts, total = await self.post_repo.get_filtered(
            status,
            str(primary_tag_id) if primary_tag_id else None,
            industry_id_strs,
            search,
            sort_by,
            sort_order,
            skip,
            page_size
        )
        enriched = await self._enrich_with_tags(posts)
        return enriched, total

    async def get_by_id(self, post_id: UUID) -> Optional[PostWithTagsResponse]:
        post = await self.post_repo.get(post_id)
        if not post:
            return None
        result = await self._enrich_with_tags([post])
        return result[0]

    async def get_by_slug(self, slug: str, admin: bool = False) -> Optional[PostWithTagsResponse]:
        post = await self.post_repo.get_by_slug(slug)
        if not post:
            return None
        if not admin:
            if not post.is_published or (post.published_at and post.published_at > utc_now()):
                return None

        result = await self._enrich_with_tags([post])
        return result[0]

    async def get_published(self) -> List[PostWithTagsResponse]:
        posts = await self.post_repo.get_published()
        return await self._enrich_with_tags(posts)

    async def create(self, data: PostCreate, author_id: str) -> PostWithTagsResponse:
        slug = create_slug(data.title)

        slug = await get_unique_slug(self.session, create_slug(data.title))
        await validate_tags_exist(self.session, data.primary_tag_id)
        await validate_industries_exist(self.session, data.industry_ids)

        post = Post(
            **data.model_dump(exclude={'industry_ids', 'username'}),
            slug=slug,
            author_id=author_id,
            updated_by=author_id,
            read_time_minutes=calculate_read_time(data.content_markdown)
        )
        created_post = await self.post_repo.create(post)

        unique_industry_ids = list(dict.fromkeys(data.industry_ids))

        for industry_id in unique_industry_ids:
            self.session.add(PostIndustry(
                post_id=created_post.id,
                industry_id=industry_id
            ))
        await self.session.commit()

        await self.activity_repo.log(created_post.id, author_id, 'create')
        result = await self._enrich_with_tags([created_post])
        return result[0]

    async def update(self, post_id: UUID, data: PostUpdate, user_id: str) -> Optional[PostWithTagsResponse]:
        post = await self.post_repo.get(post_id)
        if not post:
            return None

        # Generate new slug if title is being updated
        new_slug = None
        if data.title and data.title != post.title:
            new_slug = await get_unique_slug(self.session, create_slug(data.title))

        if data.primary_tag_id:
            await validate_tags_exist(self.session, data.primary_tag_id)

        if data.industry_ids is not None:
            await validate_industries_exist(self.session, data.industry_ids)

        changed_fields = {}
        update_data = data.model_dump(exclude_unset=True, exclude={'industry_ids', 'username'})

        for field, value in update_data.items():
            if getattr(post, field) != value:
                changed_fields[field] = {"old": getattr(post, field), "new": value}
                setattr(post, field, value)

        # Set new slug if title changed
        if new_slug:
            changed_fields['slug'] = {"old": post.slug, "new": new_slug}
            post.slug = new_slug

        if data.industry_ids is not None:
            await self.session.execute(
                delete(PostIndustry).where(PostIndustry.post_id == post_id)
            )
            await self.session.flush()

            unique_industry_ids = list(dict.fromkeys(data.industry_ids))

            for industry_id in unique_industry_ids:
                self.session.add(PostIndustry(
                    post_id=post_id,
                    industry_id=industry_id
                ))
            changed_fields['industries'] = [str(industry_id) for industry_id in unique_industry_ids]

        if changed_fields:
            if 'content_markdown' in changed_fields:
                post.read_time_minutes = calculate_read_time(post.content_markdown)
            post.updated_by = user_id
            post.updated_at = utc_now()
            await self.post_repo.update(post)

            serialized_fields = {}
            for key, value in changed_fields.items():
                if isinstance(value, dict):
                    serialized_fields[key] = {
                        k: str(v) if isinstance(v, UUID) else v
                        for k, v in value.items()
                    }
                elif isinstance(value, list):
                    serialized_fields[key] = [str(v) if isinstance(v, UUID) else v for v in value]
                else:
                    serialized_fields[key] = str(value) if isinstance(value, UUID) else value

            await self.activity_repo.log(post_id, user_id, 'update', meta={'changed_fields': serialized_fields})

        result = await self._enrich_with_tags([post])
        return result[0]

    async def publish(self, post_id: UUID, user_id: str) -> Optional[PostWithTagsResponse]:
        post = await self.post_repo.get(post_id)
        if not post:
            return None

        if not post.published_at:
            post.published_at = utc_now()
        post.is_published = True
        post.is_archived = False
        post.updated_by = user_id
        post.updated_at = utc_now()

        updated_post = await self.post_repo.update(post)
        await self.activity_repo.log(post_id, user_id, 'publish')
        result = await self._enrich_with_tags([updated_post])
        return result[0]

    async def unpublish(self, post_id: UUID, user_id: str) -> Optional[PostWithTagsResponse]:
        post = await self.post_repo.get(post_id)
        if not post:
            return None

        post.is_published = False
        post.is_archived = False
        post.updated_by = user_id
        post.updated_at = utc_now()

        updated_post = await self.post_repo.update(post)
        await self.activity_repo.log(post_id, user_id, 'unpublish')
        result = await self._enrich_with_tags([updated_post])
        return result[0]

    async def archive(self, post_id: UUID, user_id: str) -> Optional[PostWithTagsResponse]:
        post = await self.post_repo.get(post_id)
        if not post:
            return None

        post.is_archived = True
        post.is_published = False
        post.updated_by = user_id
        post.updated_at = utc_now()

        updated_post = await self.post_repo.update(post)
        await self.activity_repo.log(post_id, user_id, 'archive')
        result = await self._enrich_with_tags([updated_post])
        return result[0]

    async def delete(self, post_id: UUID, user_id: str) -> bool:
        await self.activity_repo.log(post_id, user_id, 'delete')
        return await self.post_repo.delete(post_id)

    async def get_published_filtered(
            self,
            primary_tag_slug: Optional[str] = None,
            industry_slug: Optional[str] = None,
            search: Optional[str] = None,
            sort_by: str = "published_at",
            sort_order: str = "desc",
            page: int = 1,
            page_size: int = 10
    ) -> Tuple[List[PostWithTagsResponse], int]:
        skip = (page - 1) * page_size
        posts, total = await self.post_repo.get_published_filtered(
            primary_tag_slug, industry_slug, search, sort_by, sort_order, skip, page_size
        )
        enriched = await self._enrich_with_tags(posts)
        return enriched, total