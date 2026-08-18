from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Order, OrderStatus, Review, User
from app.repositories.reviews import ReviewRepository
from app.schemas.review import ReviewCreate, ReviewUpdate


class ReviewService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ReviewRepository(db)

    def create(self, payload: ReviewCreate, customer: User) -> Review:
        order = self.db.get(Order, payload.order_id)
        if order is None or order.customer_id != customer.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivered order not found")
        if order.status != OrderStatus.delivered:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only delivered orders can be reviewed",
            )
        if not any(item.product_id == payload.product_id for item in order.items):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This order does not contain the selected product",
            )
        if self.repo.get_duplicate(customer.id, payload.product_id, payload.order_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Review already exists for this product and order",
            )
        review = Review(
            product_id=payload.product_id,
            customer_id=customer.id,
            order_id=payload.order_id,
            rating=payload.rating,
            review=payload.review,
        )
        self.db.add(review)
        self.db.commit()
        self.db.refresh(review)
        return review

    def product_reviews(self, product_id: int) -> tuple[list[Review], float]:
        reviews = self.repo.for_product(product_id)
        return reviews, self.repo.average_rating(product_id)

    def update(self, review_id: int, payload: ReviewUpdate, customer: User) -> Review:
        review = self.repo.get(review_id)
        if review is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
        if review.customer_id != customer.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Review not accessible")
        data = payload.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(review, key, value)
        self.db.commit()
        self.db.refresh(review)
        return review

    def delete(self, review_id: int, customer: User) -> None:
        review = self.repo.get(review_id)
        if review is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
        if review.customer_id != customer.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Review not accessible")
        self.db.delete(review)
        self.db.commit()

