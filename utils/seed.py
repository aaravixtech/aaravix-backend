"""
Database Seeder
Seeds admin account and sample users on first startup.
"""

import random
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session
from passlib.context import CryptContext

from models import Admin, User, Log
from config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Sample user data for seeding
SAMPLE_NAMES = [
    "Aarav Sharma", "Priya Patel", "Rahul Verma", "Sneha Gupta", "Vikram Singh",
    "Ananya Das", "Arjun Reddy", "Meera Nair", "Karthik Kumar", "Divya Menon",
    "Rohan Joshi", "Ishita Agarwal", "Siddharth Rao", "Kavya Iyer", "Aditya Mishra",
    "Riya Chopra", "Nikhil Pandey", "Pooja Saxena", "Manish Tiwari", "Shruti Bhatt",
    "Amit Kapoor", "Neha Srivastava", "Raj Malhotra", "Tanvi Desai", "Varun Bhatia",
    "Ankita Jain", "Deepak Chauhan", "Megha Kulkarni", "Harsh Dhawan", "Swati Goyal",
    "Kunal Mehta", "Pallavi Rana", "Gaurav Sen", "Ritika Arora", "Ashish Bansal",
]


def seed_admin(db: Session):
    """Create the default admin account if it doesn't exist."""
    existing = db.query(Admin).filter(Admin.username == settings.ADMIN_USERNAME).first()
    if existing:
        # Update password to match current .env value
        existing.password = pwd_context.hash(settings.ADMIN_PASSWORD)
        db.commit()
        print(f"[OK] Admin password updated: {settings.ADMIN_USERNAME}")
        return

    hashed_password = pwd_context.hash(settings.ADMIN_PASSWORD)
    admin = Admin(username=settings.ADMIN_USERNAME, password=hashed_password)
    db.add(admin)
    db.commit()
    db.refresh(admin)

    # Log admin creation
    log = Log(
        action="System: Admin account created",
        admin_id=admin.id,
        timestamp=datetime.now(timezone.utc),
    )
    db.add(log)
    db.commit()

    print(f"[OK] Admin seeded: {settings.ADMIN_USERNAME}")


def seed_users(db: Session):
    """Create sample users if the users table is empty."""
    count = db.query(User).count()
    if count > 0:
        print(f"[INFO] Users already exist ({count} found). Skipping seed.")
        return

    now = datetime.now(timezone.utc)
    statuses = ["pending", "accepted", "rejected"]
    users_to_add = []

    for i, name in enumerate(SAMPLE_NAMES):
        # Generate email from name
        email_name = name.lower().replace(" ", ".") + f"@example.com"

        # Random status with weighted distribution
        status = random.choices(
            statuses, weights=[40, 40, 20], k=1
        )[0]

        # Random creation date within the last 60 days
        days_ago = random.randint(0, 60)
        created = now - timedelta(
            days=days_ago,
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
        )

        user = User(
            name=name,
            email=email_name,
            status=status,
            created_at=created,
        )
        users_to_add.append(user)

    db.add_all(users_to_add)
    db.commit()

    print(f"[OK] Seeded {len(users_to_add)} sample users.")


def run_seed(db: Session):
    """Run all seed functions."""
    print("[*] Running database seed...")
    seed_admin(db)
    seed_users(db)
    print("[*] Seed complete.")
