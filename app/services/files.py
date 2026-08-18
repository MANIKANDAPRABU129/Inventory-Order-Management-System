from __future__ import annotations

import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import FileAsset, FilePurpose, Product, User


class FileService:
    def __init__(self, db: Session):
        self.db = db

    def save_image(self, upload: UploadFile, purpose: FilePurpose, uploaded_by: User) -> FileAsset:
        if upload.content_type not in settings.allowed_image_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only JPEG, PNG, and WEBP images are allowed",
            )

        upload.file.seek(0, 2)
        size = upload.file.tell()
        upload.file.seek(0)
        if size > settings.max_upload_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size must be {settings.max_upload_size_mb} MB or less",
            )

        original_name = Path(upload.filename or "upload").name
        suffix = Path(original_name).suffix.lower()
        folder = "products" if purpose == FilePurpose.product_image else "profiles"
        target_dir = Path(settings.upload_dir, folder)
        target_dir.mkdir(parents=True, exist_ok=True)
        stored_name = f"{uuid4().hex}{suffix}"
        target_path = target_dir / stored_name

        with target_path.open("wb") as buffer:
            shutil.copyfileobj(upload.file, buffer)

        asset = FileAsset(
            original_filename=original_name,
            stored_filename=stored_name,
            content_type=upload.content_type or "application/octet-stream",
            size_bytes=size,
            path=str(target_path.as_posix()),
            purpose=purpose,
            uploaded_by_id=uploaded_by.id,
        )
        self.db.add(asset)
        self.db.flush()
        return asset

    def attach_profile_image(self, user: User, upload: UploadFile) -> User:
        asset = self.save_image(upload, FilePurpose.profile_image, user)
        user.profile_image_id = asset.id
        self.db.commit()
        self.db.refresh(user)
        return user

    def attach_product_image(self, product: Product, upload: UploadFile, uploaded_by: User) -> Product:
        asset = self.save_image(upload, FilePurpose.product_image, uploaded_by)
        product.image_id = asset.id
        self.db.commit()
        self.db.refresh(product)
        return product

