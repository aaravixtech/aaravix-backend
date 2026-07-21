"""
User Routes
CRUD operations, accept/reject workflows, search/filter, CSV export.
"""

import io
import csv
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import get_db
from models import User, Admin, Log
from schemas import (
    UserCreate,
    UserResponse,
    UserListResponse,
    MessageResponse,
)
from auth.dependencies import get_current_admin

router = APIRouter(prefix="/api", tags=["Users"])


@router.get("/users", response_model=UserListResponse)
def get_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """
    Get paginated user list with optional filters.
    """
    query = db.query(User)

    # Filter by status
    if status_filter and status_filter in ("pending", "accepted", "rejected"):
        query = query.filter(User.status == status_filter)

    # Search by name or email
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(User.name.ilike(search_term), User.email.ilike(search_term))
        )

    # Date range filter
    if date_from:
        try:
            dt_from = datetime.fromisoformat(date_from)
            query = query.filter(User.created_at >= dt_from)
        except ValueError:
            pass

    if date_to:
        try:
            dt_to = datetime.fromisoformat(date_to)
            query = query.filter(User.created_at <= dt_to)
        except ValueError:
            pass

    # Get total count
    total = query.count()

    # Calculate pagination
    total_pages = max(1, (total + per_page - 1) // per_page)
    offset = (page - 1) * per_page

    # Fetch users
    users = query.order_by(User.created_at.desc()).offset(offset).limit(per_page).all()

    return {
        "users": [UserResponse.model_validate(u) for u in users],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """
    Create a new user with pending status.
    """
    # Check if email already exists
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists.",
        )

    user = User(
        name=user_data.name,
        email=user_data.email,
        status="pending",
        created_at=datetime.now(timezone.utc),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Log user creation
    log = Log(
        action=f"Created user: {user.name} ({user.email})",
        admin_id=admin.id,
        user_id=user.id,
        timestamp=datetime.now(timezone.utc),
    )
    db.add(log)
    db.commit()

    return UserResponse.model_validate(user)


@router.patch("/users/{user_id}/accept", response_model=MessageResponse)
def accept_user(
    user_id: int,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """
    Accept a user — update status to 'accepted'.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
        )

    user.status = "accepted"
    db.commit()

    # Log action
    log = Log(
        action=f"Accepted user: {user.name} ({user.email})",
        admin_id=admin.id,
        user_id=user.id,
        timestamp=datetime.now(timezone.utc),
    )
    db.add(log)
    db.commit()

    return {"message": f"User '{user.name}' has been accepted."}


@router.patch("/users/{user_id}/reject", response_model=MessageResponse)
def reject_user(
    user_id: int,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """
    Reject a user — update status to 'rejected'.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
        )

    user.status = "rejected"
    db.commit()

    # Log action
    log = Log(
        action=f"Rejected user: {user.name} ({user.email})",
        admin_id=admin.id,
        user_id=user.id,
        timestamp=datetime.now(timezone.utc),
    )
    db.add(log)
    db.commit()

    return {"message": f"User '{user.name}' has been rejected."}


@router.get("/users/export")
def export_users_csv(
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None),
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """
    Export users as CSV file.
    """
    query = db.query(User)

    if status_filter and status_filter in ("pending", "accepted", "rejected"):
        query = query.filter(User.status == status_filter)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(User.name.ilike(search_term), User.email.ilike(search_term))
        )

    users = query.order_by(User.created_at.desc()).all()

    # Generate CSV
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Name", "Email", "Status", "Created At"])
    for u in users:
        writer.writerow([u.id, u.name, u.email, u.status, u.created_at.isoformat() if u.created_at else ""])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=users_export.csv"},
    )
