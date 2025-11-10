from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.models import EntityType


class ImageBase(BaseModel):
    """Base image schema"""
    filename: str
    file_size: int
    mime_type: str


class Image(ImageBase):
    """Schema for image response"""
    id: int
    file_path: str
    entity_type: EntityType
    entity_id: int
    thumbnail_path: Optional[str] = None
    uploaded_at: datetime
    url: str
    thumbnail_url: Optional[str] = None

    class Config:
        from_attributes = True


class ImageUploadResponse(BaseModel):
    """Schema for image upload response"""
    id: int
    filename: str
    url: str
    thumbnail_url: Optional[str] = None
