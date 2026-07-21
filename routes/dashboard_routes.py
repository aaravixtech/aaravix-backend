"""
Dashboard Routes
Stats overview and analytics data for charts.
"""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date

from database import get_db
from models import User, Admin
from schemas import DashboardStats, AnalyticsResponse, DailyCount, MonthlyCount
from auth.dependencies import get_current_admin

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """
    Get overview statistics: total, accepted, rejected, pending users.
    """
    total = db.query(func.count(User.id)).scalar() or 0
    accepted = (
        db.query(func.count(User.id)).filter(User.status == "accepted").scalar() or 0
    )
    rejected = (
        db.query(func.count(User.id)).filter(User.status == "rejected").scalar() or 0
    )
    pending = (
        db.query(func.count(User.id)).filter(User.status == "pending").scalar() or 0
    )

    return DashboardStats(
        total_users=total,
        accepted_users=accepted,
        rejected_users=rejected,
        pending_users=pending,
    )


@router.get("/analytics", response_model=AnalyticsResponse)
def get_analytics(
    admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """
    Get analytics data: daily registrations, monthly growth, ratios, etc.
    """
    now = datetime.now(timezone.utc)

    # ── Daily registrations (last 30 days) ───────────────────
    thirty_days_ago = now - timedelta(days=30)
    daily_data = (
        db.query(
            func.date(User.created_at).label("date"),
            func.count(User.id).label("count"),
        )
        .filter(User.created_at >= thirty_days_ago)
        .group_by(func.date(User.created_at))
        .order_by(func.date(User.created_at))
        .all()
    )

    # Fill missing days with 0
    daily_registrations = []
    date_counts = {str(row.date): row.count for row in daily_data}
    for i in range(30):
        day = (thirty_days_ago + timedelta(days=i)).date()
        daily_registrations.append(
            DailyCount(date=str(day), count=date_counts.get(str(day), 0))
        )

    # ── Monthly growth (last 6 months) ──────────────────────
    monthly_data = []
    for i in range(5, -1, -1):
        month_start = (now.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year + 1, month=1)
        else:
            month_end = month_start.replace(month=month_start.month + 1)

        count = (
            db.query(func.count(User.id))
            .filter(User.created_at >= month_start, User.created_at < month_end)
            .scalar()
            or 0
        )
        monthly_data.append(
            MonthlyCount(month=month_start.strftime("%b %Y"), count=count)
        )

    # ── Accept vs Reject ratio ──────────────────────────────
    accepted = (
        db.query(func.count(User.id)).filter(User.status == "accepted").scalar() or 0
    )
    rejected = (
        db.query(func.count(User.id)).filter(User.status == "rejected").scalar() or 0
    )
    pending = (
        db.query(func.count(User.id)).filter(User.status == "pending").scalar() or 0
    )
    total = accepted + rejected + pending

    # ── Conversion rate ─────────────────────────────────────
    conversion_rate = round((accepted / total * 100) if total > 0 else 0, 1)

    # ── Growth percentage (this month vs last month) ────────
    this_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    last_month_start = (this_month_start - timedelta(days=1)).replace(day=1)

    this_month_count = (
        db.query(func.count(User.id))
        .filter(User.created_at >= this_month_start)
        .scalar()
        or 0
    )
    last_month_count = (
        db.query(func.count(User.id))
        .filter(User.created_at >= last_month_start, User.created_at < this_month_start)
        .scalar()
        or 0
    )

    if last_month_count > 0:
        growth_percentage = round(
            ((this_month_count - last_month_count) / last_month_count) * 100, 1
        )
    else:
        growth_percentage = 100.0 if this_month_count > 0 else 0.0

    # ── Active users (accepted in last 7 days) ──────────────
    seven_days_ago = now - timedelta(days=7)
    active_users_7d = (
        db.query(func.count(User.id))
        .filter(User.status == "accepted", User.created_at >= seven_days_ago)
        .scalar()
        or 0
    )

    return AnalyticsResponse(
        daily_registrations=daily_registrations,
        monthly_growth=monthly_data,
        accept_reject_ratio={
            "accepted": accepted,
            "rejected": rejected,
            "pending": pending,
        },
        conversion_rate=conversion_rate,
        growth_percentage=growth_percentage,
        active_users_7d=active_users_7d,
    )
