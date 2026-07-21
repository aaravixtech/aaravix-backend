"""
Admin Dashboard — FastAPI Application
Main entry point with CORS, static file serving, and startup events.
"""

import sys
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import settings
from database import init_db, SessionLocal
from utils.seed import run_seed

# Import routers
from routes.auth_routes import router as auth_router
from routes.user_routes import router as user_router
from routes.dashboard_routes import router as dashboard_router
from routes.log_routes import router as log_router
from routes.application_routes import router as application_router
from routes.contact_routes import router as contact_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Startup: initialize DB and seed data
    print("[*] Starting Admin Dashboard...")
    init_db()
    db = SessionLocal()
    try:
        run_seed(db)
    finally:
        db.close()
    yield
    # Shutdown
    print("[*] Shutting down Admin Dashboard...")


# Create FastAPI app
app = FastAPI(
    title="Admin Dashboard API",
    description="A production-ready SaaS admin dashboard with user management, analytics, and activity logging.",
    version="1.0.0",
    lifespan=lifespan,
)

# ─── CORS Middleware ─────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Include Routers ────────────────────────────────────
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(dashboard_router)
app.include_router(log_router)
app.include_router(application_router)
app.include_router(contact_router)

# ─── Mount Frontend Static Files ────────────────────────
frontend_dir = Path(__file__).parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/frontend", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")
    print(f"[OK] Frontend mounted from: {frontend_dir}")
else:
    print(f"[WARN] Frontend directory not found at: {frontend_dir}")

# ─── Mount Uploads Directory ────────────────────────────
uploads_dir = Path(__file__).parent / "uploads"
if not uploads_dir.exists():
    uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/api/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")


# ─── Root Redirect ──────────────────────────────────────
@app.get("/")
def root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/frontend/login.html")


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


