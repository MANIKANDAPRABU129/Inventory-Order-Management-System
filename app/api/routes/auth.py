from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, require_roles
from app.core.security import create_access_token
from app.models import User, UserRole
from app.schemas.common import Message
from app.schemas.user import ChangePassword, Token, UserLogin, UserRead, UserRegister, UserUpdate
from app.services.auth import AuthService
from app.services.files import FileService


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)) -> Token:
    user = AuthService(db).register_customer(payload)
    token = create_access_token(str(user.id))
    return Token(access_token=token, user=user)


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_staff_or_admin(
    payload: UserRegister,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
) -> User:
    return AuthService(db).create_user_as_admin(payload)


@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)) -> Token:
    token, user = AuthService(db).login(payload.email, payload.password)
    return Token(access_token=token, user=user)


@router.get("/profile", response_model=UserRead)
def profile(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.put("/profile", response_model=UserRead)
def update_profile(
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    return AuthService(db).update_profile(current_user, payload)


@router.post("/profile/image", response_model=UserRead)
def upload_profile_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    return FileService(db).attach_profile_image(current_user, file)


@router.put("/change-password", response_model=Message)
def change_password(
    payload: ChangePassword,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Message:
    AuthService(db).change_password(current_user, payload)
    return Message(detail="Password changed successfully")

