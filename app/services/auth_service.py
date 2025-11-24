# app/services/auth_service.py
import httpx
from typing import Optional
from app.core.config import settings
from app.schemas.auth import LoginRequest, TokenResponse


class AuthService:
    def __init__(self):
        self.auth_url = settings.EXTERNAL_AUTH_URL
        self.client_id = settings.EXTERNAL_AUTH_CLIENT_ID
        self.client_secret = settings.EXTERNAL_AUTH_CLIENT_SECRET
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(10),
            limits=httpx.Limits(max_connections=20, max_keepalive_connections=10),
            follow_redirects=True
        )

    async def login(self, credentials: LoginRequest) -> Optional[TokenResponse]:
        payload = {
            "username": credentials.username,
            "password": credentials.password,
            "grant_type": "password",
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }

        try:
            response = await self._client.post(f"{self.auth_url}/auth/token", json=payload)
            if response.status_code == 200:
                return TokenResponse(**response.json())
            return None
        except httpx.RequestError:
            return None

    async def validate_token(self, token: str) -> bool:
        import time
        headers = {"Authorization": f"Bearer {token}"}
        start = time.time()
        try:
            response = await self._client.get(f"{self.auth_url}/api/validate-token", headers=headers)
            end = time.time() - start
            print(f"Validate token took {end} seconds")
            if response.status_code == 200:
                data = response.json()
                return data.get("success", False)
            return False
        except httpx.RequestError:
            return False

    async def close(self):
        await self._client.aclose()