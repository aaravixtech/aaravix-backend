from typing import List
import os
import shutil
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from database import get_db
from models import JobApplication
from schemas import JobApplicationResponse, JobApplicationListResponse, JobApplicationStatusUpdate
from auth.dependencies import get_current_admin

router = APIRouter(prefix="/api/applications", tags=["Applications"])

# Ensure uploads directory exists
UPLOAD_DIR = "uploads/resumes"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/", response_model=JobApplicationResponse, status_code=status.HTTP_201_CREATED)
def submit_application(
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    skills: str = Form(...),
    resume: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Public endpoint to submit a job application with a resume file."""
    # Ensure it's a valid extension (basic check)
    if not (resume.filename.endswith(".pdf") or resume.filename.endswith(".doc") or resume.filename.endswith(".docx")):
        raise HTTPException(status_code=400, detail="Only PDF, DOC, and DOCX files are allowed.")
    
    # Generate unique filename to prevent overwriting
    ext = resume.filename.split('.')[-1]
    unique_filename = f"{uuid.uuid4().hex}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # Save the file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(resume.file, buffer)
        
    # Store in database
    relative_path = f"/api/uploads/resumes/{unique_filename}"
    new_app = JobApplication(
        first_name=first_name,
        last_name=last_name,
        email=email,
        skills=skills,
        resume_path=relative_path,
        status="pending"
    )
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    return new_app


@router.get("/", response_model=JobApplicationListResponse)
def get_applications(
    page: int = 1, 
    per_page: int = 20, 
    status_filter: str = None,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):
    """Admin endpoint to list job applications."""
    query = db.query(JobApplication)
    
    if status_filter:
        query = query.filter(JobApplication.status == status_filter)
        
    total = query.count()
    total_pages = (total + per_page - 1) // per_page
    
    applications = query.order_by(desc(JobApplication.created_at)).offset((page - 1) * per_page).limit(per_page).all()
    
    return {
        "applications": applications,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }


@router.patch("/{app_id}/status", response_model=JobApplicationResponse)
def update_application_status(
    app_id: int, 
    update_data: JobApplicationStatusUpdate,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):
    """Admin endpoint to approve or reject a job application."""
    app = db.query(JobApplication).filter(JobApplication.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
        
    if update_data.status not in ["pending", "approved", "rejected"]:
        raise HTTPException(status_code=400, detail="Invalid status")
        
    app.status = update_data.status
    db.commit()
    db.refresh(app)
    
    return app


@router.delete("/{app_id}", response_model=dict)
def delete_application(
    app_id: int,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):
    """Admin endpoint to delete a job application."""
    app = db.query(JobApplication).filter(JobApplication.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    
    # Optionally delete the resume file
    if app.resume_path:
        file_path = app.resume_path.replace("/api/uploads/", "uploads/")
        if os.path.exists(file_path):
            os.remove(file_path)
    
    db.delete(app)
    db.commit()
    return {"message": "Application deleted successfully"}

