from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_roles
from app.models import Review, User, UserRole
from app.schemas.common import Message
from app.schemas.review import ProductReviews, ReviewCreate, ReviewRead, ReviewUpdate
from app.services.reviews import ReviewService


router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.post("", response_model=ReviewRead, status_code=status.HTTP_201_CREATED)
def create_review(
    payload: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.customer)),
) -> Review:
    return ReviewService(db).create(payload, current_user)


@router.get("/product/{product_id}", response_model=ProductReviews)
def product_reviews(product_id: int, db: Session = Depends(get_db)) -> ProductReviews:
    reviews, average = ReviewService(db).product_reviews(product_id)
    return ProductReviews(product_id=product_id, average_rating=average, reviews=reviews)


@router.put("/{review_id}", response_model=ReviewRead)
def update_review(
    review_id: int,
    payload: ReviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.customer)),
) -> Review:
    return ReviewService(db).update(review_id, payload, current_user)


@router.delete("/{review_id}", response_model=Message)
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.customer)),
) -> Message:
    ReviewService(db).delete(review_id, current_user)
    return Message(detail="Review deleted successfully")

