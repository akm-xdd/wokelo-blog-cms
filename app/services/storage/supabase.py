# app/services/storage/supabase.py
from typing import BinaryIO

from supabase import create_client, Client
from app.services.storage.base import StorageProvider
from app.core.config import settings
import uuid


class SupabaseStorage(StorageProvider):
    def __init__(self):
        self.client: Client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_KEY
        )
        self.bucket = settings.SUPABASE_BUCKET

    async def upload(self, file: BinaryIO, filename: str, content_type: str) -> str:
        file_path = f"{uuid.uuid4()}_{filename}"

        self.client.storage.from_(self.bucket).upload(
            file_path,
            file.read(),
            {"content-type": content_type}
        )

        return self.client.storage.from_(self.bucket).get_public_url(file_path)

    async def delete(self, url: str) -> bool:
        # Extract file path from URL
        file_path = url.split(f"{self.bucket}/")[-1]
        self.client.storage.from_(self.bucket).remove([file_path])
        return True