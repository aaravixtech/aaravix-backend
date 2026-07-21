"""
Log Routes
Admin activity log retrieval with pagination.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import get_db
from models import Admin, Log
from schemas import LogResponse, LogListResponse
from auth.dependencies import get_current_admin

router = APIRouter(prefix="/api", tags=["Logs"])


@router.get("/logs", response_model=LogListResponse)
def get_logs(
    page: int = Query(1, ge=1),
    per_page: int = Query(15, ge=1, le=100),
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """
    Get paginated admin activity logs.
    """
    query = db.query(Log)

    total = query.count()
    total_pages = max(1, (total + per_page - 1) // per_page)
    offset = (page - 1) * per_page

    logs = query.order_by(Log.timestamp.desc()).offset(offset).limit(per_page).all()

    return {
        "logs": [LogResponse.model_validate(l) for l in logs],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }
