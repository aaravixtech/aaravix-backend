"""
Database Models
SQLAlchemy ORM models for users, admins, and activity logs.
"""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Enum as SAEnum,
)
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    """Registered users managed by the admin."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    status = Column(
        SAEnum("pending", "accepted", "rejected", name="user_status"),
        default="pending",
        nullable=False,
    )
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationship
    logs = relationship("Log", back_populates="user")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Admin(Base):
    """Admin users who manage the dashboard."""

    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(150), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)  # bcrypt hash

    # Relationship
    logs = relationship("Log", back_populates="admin")

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
        }


class Log(Base):
    """Activity logs tracking admin actions."""

    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    action = Column(String(255), nullable=False)
    admin_id = Column(Integer, ForeignKey("admins.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    timestamp = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    admin = relationship("Admin", back_populates="logs")
    user = relationship("User", back_populates="logs")

    def to_dict(self):
        return {
            "id": self.id,
            "action": self.action,
            "admin_id": self.admin_id,
            "user_id": self.user_id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }


class JobApplication(Base):
    """Job applications submitted through the public website."""

    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False)
    skills = Column(String(200), nullable=False)
    resume_path = Column(String(255), nullable=False)
    status = Column(
        SAEnum("pending", "approved", "rejected", name="job_status"),
        default="pending",
        nullable=False,
    )
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    def to_dict(self):
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "skills": self.skills,
            "resume_path": self.resume_path,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ContactMessage(Base):
    """Contact form messages submitted through the public website."""

    __tablename__ = "contact_messages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    email = Column(String(150), nullable=False)
    message = Column(String(1000), nullable=False)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "message": self.message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
