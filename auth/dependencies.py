"""
Authentication Dependencies
FastAPI dependency to extract and validate admin from JWT cookie.
"""

from fastapi import Request, HTTPException, status, Depends
from sqlalchemy.orm import Session

from auth.jwt_handler import verify_token
from database import get_db
from models import Admin


def get_current_admin(request: Request, db: Session = Depends(get_db)) -> Admin:
    """
    FastAPI dependency: extracts JWT from HTTP-only cookie,
    verifies it, and returns the Admin object.
    
    Raises 401 if token is missing, invalid, or admin not found.
    """
    token = request.cookies.get("access_token")

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Please log in.",
        )

    # Strip 'Bearer ' prefix if present
    if token.startswith("Bearer "):
        token = token[7:]

    payload = verify_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        )

    admin_username = payload.get("sub")
    if admin_username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload.",
        )

    admin = db.query(Admin).filter(Admin.username == admin_username).first()
    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin not found.",
        )

    return admin
