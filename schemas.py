"""
Pydantic Schemas
Request/response validation and serialization models.
"""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr


# ─── Auth Schemas ────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str
    password: str


class AdminResponse(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True


# ─── User Schemas ────────────────────────────────────────

class UserCreate(BaseModel):
    name: str
    email: EmailStr


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    status: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    users: List[UserResponse]
    total: int
    page: int
    per_page: int
    total_pages: int


# ─── Dashboard Schemas ───────────────────────────────────

class DashboardStats(BaseModel):
    total_users: int
    accepted_users: int
    rejected_users: int
    pending_users: int


class DailyCount(BaseModel):
    date: str
    count: int


class MonthlyCount(BaseModel):
    month: str
    count: int


class AnalyticsResponse(BaseModel):
    daily_registrations: List[DailyCount]
    monthly_growth: List[MonthlyCount]
    accept_reject_ratio: dict
    conversion_rate: float
    growth_percentage: float
    active_users_7d: int


# ─── Log Schemas ─────────────────────────────────────────

class LogResponse(BaseModel):
    id: int
    action: str
    admin_id: Optional[int] = None
    user_id: Optional[int] = None
    timestamp: Optional[datetime] = None

    class Config:
        from_attributes = True


class LogListResponse(BaseModel):
    logs: List[LogResponse]
    total: int
    page: int
    per_page: int
    total_pages: int


# ─── Generic Schemas ─────────────────────────────────────

class MessageResponse(BaseModel):
    message: str


# ─── Job Application Schemas ─────────────────────────────

class JobApplicationResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str
    skills: str
    resume_path: str
    status: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class JobApplicationStatusUpdate(BaseModel):
    status: str


class JobApplicationListResponse(BaseModel):
    applications: List[JobApplicationResponse]
    total: int
    page: int
    per_page: int
    total_pages: int


# ─── Contact Message Schemas ─────────────────────────────

class ContactMessageCreate(BaseModel):
    name: str
    email: EmailStr
    message: str


class ContactMessageResponse(BaseModel):
    id: int
    name: str
    email: str
    message: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ContactMessageListResponse(BaseModel):
    messages: List[ContactMessageResponse]
    total: int
    page: int
    per_page: int
    total_pages: int
