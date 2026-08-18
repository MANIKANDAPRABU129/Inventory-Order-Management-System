from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_roles
from app.models import User, UserRole
from app.schemas.dashboard import AdminDashboard, CustomerDashboard, StaffDashboard
from app.services.dashboard import DashboardService


router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/admin", response_model=AdminDashboard)
def admin_dashboard(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
) -> AdminDashboard:
    return DashboardService(db).admin()


@router.get("/staff", response_model=StaffDashboard)
def staff_dashboard(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin, UserRole.staff)),
) -> StaffDashboard:
    return DashboardService(db).staff()


@router.get("/customer", response_model=CustomerDashboard)
def customer_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.customer)),
) -> CustomerDashboard:
    return DashboardService(db).customer(current_user)

