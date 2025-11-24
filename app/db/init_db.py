# app/db/init_db.py
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from uuid import uuid4


async def init_db(session: AsyncSession):
    print("DB Initialized")