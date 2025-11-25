# app/db/session.py
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from typing import AsyncGenerator
from sqlalchemy.pool import StaticPool

"""
TODO: Postgres pe dalna hai seed data ke sath. 
"""

DATABASE_URL = "sqlite+aiosqlite:///./wokelo_blog.db"

engine = create_async_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False}, poolclass=StaticPool, pool_pre_ping=True,)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session