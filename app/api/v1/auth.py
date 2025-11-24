# app/api/v1/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.common import DataResponse
from app.services.auth_service import AuthService
from app.api.deps import get_auth_service, get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=DataResponse[TokenResponse])
async def login(
        credentials: LoginRequest,
        auth_service: AuthService = Depends(get_auth_service)
):
    token_data = await auth_service.login(credentials)

    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    return DataResponse(
        success=True,
        data=token_data,
        message="Login successful"
    )

@router.get("/verify", response_model=DataResponse[dict])
async def verify_token(
    current_user: str = Depends(get_current_user)
):
    return DataResponse(
        success=True,
        data={"valid": True},
        message="Token is valid"
    )