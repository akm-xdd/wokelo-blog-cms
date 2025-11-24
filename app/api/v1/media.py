# app/api/v1/media.py
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from app.services.storage.supabase import SupabaseStorage
from app.schemas.common import DataResponse
from app.api.deps import get_current_user

router = APIRouter(prefix="/media", tags=["media"])


@router.post("/upload", response_model=DataResponse[dict])
async def upload_media(file: UploadFile = File(...), current_user: str = Depends(get_current_user),):
    if not file.content_type.startswith("image/"):
        raise HTTPException(400, "Only images allowed")

    storage = SupabaseStorage()
    url = await storage.upload(file.file, file.filename, file.content_type)

    return DataResponse(success=True, data={"url": url, "filename": file.filename})