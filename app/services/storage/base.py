# app/services/storage/base.py
from abc import ABC, abstractmethod
from typing import BinaryIO


class StorageProvider(ABC):
    @abstractmethod
    async def upload(self, file: BinaryIO, filename: str, content_type: str) -> str:
        """Upload file and return public URL"""
        pass

    @abstractmethod
    async def delete(self, url: str) -> bool:
        """Delete file by URL"""
        pass