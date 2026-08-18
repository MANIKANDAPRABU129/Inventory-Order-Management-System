from __future__ import annotations

from fastapi import BackgroundTasks, HTTPException, status
from sqlalchemy.orm import Session

from app.models import NotificationType, Order, OrderStatus, Payment, PaymentStatus, User, UserRole
from app.repositories.payments import PaymentRepository
from app.schemas.payment import PaymentCreate
from app.services.notifications import NotificationService


class PaymentService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = PaymentRepository(db)

    def create(
        self,
        payload: PaymentCreate,
        user: User,
        background_tasks: BackgroundTasks | None = None,
    ) -> Payment:
        order = self.db.get(Order, payload.order_id)
        if order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        if user.role == UserRole.customer and order.customer_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Order not accessible")
        if order.status == OrderStatus.cancelled:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot pay for cancelled order")
        if self.repo.get_by_order_id(order.id):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Payment already exists for this order")

        payment = Payment(
            order_id=order.id,
            amount=order.total_amount,
            payment_method=payload.payment_method,
            status=PaymentStatus.paid,
        )
        self.db.add(payment)
        self.db.flush()
        NotificationService(self.db).create(
            user_id=order.customer_id,
            title="Payment completed",
            message=f"Payment for order #{order.id} has been completed",
            notification_type=NotificationType.payment_completed,
            background_tasks=background_tasks,
            payload={"order_id": order.id, "payment_id": payment.id},
        )
        self.db.commit()
        self.db.refresh(payment)
        return payment

    def get(self, payment_id: int, user: User) -> Payment:
        payment = self.repo.get(payment_id)
        if payment is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
        if user.role == UserRole.customer and payment.order.customer_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Payment not accessible")
        return payment

    def refund(self, payment_id: int, user: User) -> Payment:
        payment = self.get(payment_id, user)
        if payment.status == PaymentStatus.refunded:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Payment already refunded")
        if payment.status != PaymentStatus.paid:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only paid payments can be refunded")
        payment.status = PaymentStatus.refunded
        self.db.commit()
        self.db.refresh(payment)
        return payment

