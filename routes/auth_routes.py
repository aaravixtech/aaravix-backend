"""
Auth Routes
Handles admin login, logout, and session verification.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from database import get_db
from models import Admin, Log
from schemas import LoginRequest, AdminResponse, MessageResponse
from auth.jwt_handler import create_access_token
from auth.dependencies import get_current_admin

router = APIRouter(prefix="/api", tags=["Authentication"])

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/login", response_model=MessageResponse)
def login(request: LoginRequest, response: Response, db: Session = Depends(get_db)):
    """
    Authenticate admin and set JWT in HTTP-only cookie.
    """
    # Find admin by username
    admin = db.query(Admin).filter(Admin.username == request.username).first()
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    # Verify password
    if not pwd_context.verify(request.password, admin.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    # Create JWT token
    access_token = create_access_token(data={"sub": admin.username, "admin_id": admin.id})

    # Set HTTP-only cookie
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        secure=False,  # Set True in production with HTTPS
        samesite="lax",
        max_age=3600,  # 1 hour
        path="/",
    )

    # Log admin login
    log = Log(
        action=f"Admin logged in: {admin.username}",
        admin_id=admin.id,
        timestamp=datetime.now(timezone.utc),
    )
    db.add(log)
    db.commit()

    return {"message": "Login successful"}


@router.post("/logout", response_model=MessageResponse)
def logout(
    response: Response,
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """
    Clear the auth cookie to log out.
    """
    # Log admin logout
    log = Log(
        action=f"Admin logged out: {admin.username}",
        admin_id=admin.id,
        timestamp=datetime.now(timezone.utc),
    )
    db.add(log)
    db.commit()

    response.delete_cookie(key="access_token", path="/")
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=AdminResponse)
def get_me(admin: Admin = Depends(get_current_admin)):
    """
    Return current authenticated admin info.
    """
    return admin
