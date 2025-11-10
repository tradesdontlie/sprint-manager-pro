from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import os
import shutil
from datetime import datetime
from PIL import Image
from pathlib import Path
from app.core.database import get_db
from app.core.config import settings
from app.models.models import ImageModel, EntityType, TaskModel, SprintModel
from app.schemas.image import ImageUploadResponse

router = APIRouter(tags=["images"])

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.join(settings.UPLOAD_DIR, "thumbnails"), exist_ok=True)


def generate_thumbnail(image_path: str, thumbnail_path: str, size: tuple = (200, 200)):
    """Generate a thumbnail for an image"""
    try:
        with Image.open(image_path) as img:
            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            img.thumbnail(size)
            img.save(thumbnail_path, "JPEG")
        return thumbnail_path
    except Exception as e:
        print(f"Error generating thumbnail: {e}")
        return None


@router.post("/tasks/{task_id}/images", response_model=List[ImageUploadResponse], status_code=status.HTTP_201_CREATED)
async def upload_task_images(
    task_id: int,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Upload one or more images to a task"""
    # Verify task exists
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    uploaded_images = []

    for file in files:
        # Validate file extension
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"File type {file_ext} not allowed")

        # Generate unique filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S%f")
        unique_filename = f"task_{task_id}_{timestamp}{file_ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)

        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Get file size
        file_size = os.path.getsize(file_path)

        # Validate file size
        if file_size > settings.MAX_UPLOAD_SIZE:
            os.remove(file_path)
            raise HTTPException(status_code=400, detail="File too large")

        # Generate thumbnail for images
        thumbnail_path = None
        if file_ext in ['.png', '.jpg', '.jpeg', '.gif']:
            thumbnail_filename = f"thumb_{unique_filename}.jpg"
            thumbnail_full_path = os.path.join(settings.UPLOAD_DIR, "thumbnails", thumbnail_filename)
            thumbnail_path = generate_thumbnail(file_path, thumbnail_full_path)
            if thumbnail_path:
                thumbnail_path = f"thumbnails/{thumbnail_filename}"

        # Create database record
        db_image = ImageModel(
            filename=file.filename,
            file_path=unique_filename,
            file_size=file_size,
            mime_type=file.content_type or "application/octet-stream",
            entity_type=EntityType.task,
            entity_id=task_id,
            task_id=task_id,
            thumbnail_path=thumbnail_path
        )
        db.add(db_image)
        db.commit()
        db.refresh(db_image)

        uploaded_images.append(ImageUploadResponse(
            id=db_image.id,
            filename=db_image.filename,
            url=f"/api/v1/images/{db_image.id}",
            thumbnail_url=f"/api/v1/images/{db_image.id}/thumbnail" if thumbnail_path else None
        ))

    return uploaded_images


@router.post("/sprints/{sprint_id}/images", response_model=List[ImageUploadResponse], status_code=status.HTTP_201_CREATED)
async def upload_sprint_images(
    sprint_id: int,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Upload one or more images to a sprint"""
    # Verify sprint exists
    sprint = db.query(SprintModel).filter(SprintModel.id == sprint_id).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")

    uploaded_images = []

    for file in files:
        # Validate file extension
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"File type {file_ext} not allowed")

        # Generate unique filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S%f")
        unique_filename = f"sprint_{sprint_id}_{timestamp}{file_ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)

        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Get file size
        file_size = os.path.getsize(file_path)

        # Validate file size
        if file_size > settings.MAX_UPLOAD_SIZE:
            os.remove(file_path)
            raise HTTPException(status_code=400, detail="File too large")

        # Generate thumbnail for images
        thumbnail_path = None
        if file_ext in ['.png', '.jpg', '.jpeg', '.gif']:
            thumbnail_filename = f"thumb_{unique_filename}.jpg"
            thumbnail_full_path = os.path.join(settings.UPLOAD_DIR, "thumbnails", thumbnail_filename)
            thumbnail_path = generate_thumbnail(file_path, thumbnail_full_path)
            if thumbnail_path:
                thumbnail_path = f"thumbnails/{thumbnail_filename}"

        # Create database record
        db_image = ImageModel(
            filename=file.filename,
            file_path=unique_filename,
            file_size=file_size,
            mime_type=file.content_type or "application/octet-stream",
            entity_type=EntityType.sprint,
            entity_id=sprint_id,
            sprint_id=sprint_id,
            thumbnail_path=thumbnail_path
        )
        db.add(db_image)
        db.commit()
        db.refresh(db_image)

        uploaded_images.append(ImageUploadResponse(
            id=db_image.id,
            filename=db_image.filename,
            url=f"/api/v1/images/{db_image.id}",
            thumbnail_url=f"/api/v1/images/{db_image.id}/thumbnail" if thumbnail_path else None
        ))

    return uploaded_images


@router.get("/tasks/{task_id}/images", response_model=List[ImageUploadResponse])
def list_task_images(task_id: int, db: Session = Depends(get_db)):
    """List all images for a task"""
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    images = db.query(ImageModel).filter(
        ImageModel.entity_type == EntityType.task,
        ImageModel.entity_id == task_id
    ).all()

    return [
        ImageUploadResponse(
            id=img.id,
            filename=img.filename,
            url=f"/api/v1/images/{img.id}",
            thumbnail_url=f"/api/v1/images/{img.id}/thumbnail" if img.thumbnail_path else None
        )
        for img in images
    ]


@router.get("/sprints/{sprint_id}/images", response_model=List[ImageUploadResponse])
def list_sprint_images(sprint_id: int, db: Session = Depends(get_db)):
    """List all images for a sprint"""
    sprint = db.query(SprintModel).filter(SprintModel.id == sprint_id).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")

    images = db.query(ImageModel).filter(
        ImageModel.entity_type == EntityType.sprint,
        ImageModel.entity_id == sprint_id
    ).all()

    return [
        ImageUploadResponse(
            id=img.id,
            filename=img.filename,
            url=f"/api/v1/images/{img.id}",
            thumbnail_url=f"/api/v1/images/{img.id}/thumbnail" if img.thumbnail_path else None
        )
        for img in images
    ]


@router.get("/images/{image_id}")
def get_image(image_id: int, db: Session = Depends(get_db)):
    """Get full-size image file"""
    image = db.query(ImageModel).filter(ImageModel.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    file_path = os.path.join(settings.UPLOAD_DIR, image.file_path)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Image file not found")

    return FileResponse(file_path, media_type=image.mime_type, filename=image.filename)


@router.get("/images/{image_id}/thumbnail")
def get_thumbnail(image_id: int, db: Session = Depends(get_db)):
    """Get thumbnail image"""
    image = db.query(ImageModel).filter(ImageModel.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    if not image.thumbnail_path:
        # Return full image if no thumbnail
        file_path = os.path.join(settings.UPLOAD_DIR, image.file_path)
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Image file not found")
        return FileResponse(file_path, media_type=image.mime_type)

    thumbnail_full_path = os.path.join(settings.UPLOAD_DIR, image.thumbnail_path)
    if not os.path.exists(thumbnail_full_path):
        raise HTTPException(status_code=404, detail="Thumbnail not found")

    return FileResponse(thumbnail_full_path, media_type="image/jpeg")


@router.delete("/images/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_image(image_id: int, db: Session = Depends(get_db)):
    """Delete an image"""
    image = db.query(ImageModel).filter(ImageModel.id == image_id).first()
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    # Delete files
    file_path = os.path.join(settings.UPLOAD_DIR, image.file_path)
    if os.path.exists(file_path):
        os.remove(file_path)

    if image.thumbnail_path:
        thumbnail_path = os.path.join(settings.UPLOAD_DIR, image.thumbnail_path)
        if os.path.exists(thumbnail_path):
            os.remove(thumbnail_path)

    # Delete database record
    db.delete(image)
    db.commit()
    return None
