# app/api/deps.py
from typing import AsyncGenerator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel.ext.asyncio.session import AsyncSession
from app.db.session import async_session
from app.services.auth_service import AuthService
from app.services.storage.supabase import SupabaseStorage

security = HTTPBearer()

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session

def get_auth_service() -> AuthService:
    from app.main import auth_client
    return AuthService(auth_client)

async def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        auth_service: AuthService = Depends(get_auth_service)
) -> str:
    token = credentials.credentials
    is_valid = await auth_service.validate_token(token)
    print(is_valid)

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication creds",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return token

def get_storage() -> SupabaseStorage:
    from app.main import storage_client
    return storage_client
