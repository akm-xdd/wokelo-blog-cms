# app/services/storage/supabase.py
from typing import BinaryIO
from supabase import create_client, Client
from app.services.storage.base import StorageProvider
from app.core.config import settings
from app.utils.uploads import validate_file_size, convert_to_webp, FileValidationError
import uuid


class SupabaseStorage(StorageProvider):
    def __init__(self):
        self.client: Client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_KEY
        )
        self.bucket = settings.SUPABASE_BUCKET
        self.max_size_mb = 5

    async def upload(self, file: BinaryIO, filename: str, content_type: str) -> str:
        file_content = file.read()
        file.seek(0)

        # Validate file size
        validate_file_size(file_content, self.max_size_mb)

        # Convert to WebP if it's an image
        if content_type.startswith('image/'):
            file_content, filename = convert_to_webp(file_content, filename)
            content_type = 'image/webp'

        # Upload to Supabase
        file_path = f"{uuid.uuid4()}_{filename}"

        self.client.storage.from_(self.bucket).upload(
            file_path,
            file_content,
            {"content-type": content_type}
        )

        return self.client.storage.from_(self.bucket).get_public_url(file_path)

    async def delete(self, url: str) -> bool:
        file_path = url.split(f"{self.bucket}/")[-1]
        self.client.storage.from_(self.bucket).remove([file_path])
        return True