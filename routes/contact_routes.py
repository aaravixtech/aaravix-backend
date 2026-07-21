from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from database import get_db
from models import ContactMessage
from schemas import ContactMessageCreate, ContactMessageResponse, ContactMessageListResponse
from auth.dependencies import get_current_admin

router = APIRouter(prefix="/api/contact", tags=["Contact"])


@router.post("/", response_model=ContactMessageResponse, status_code=status.HTTP_201_CREATED)
def submit_contact_message(
    message_data: ContactMessageCreate,
    db: Session = Depends(get_db)
):
    """Public endpoint to submit a contact form message."""
    new_message = ContactMessage(
        name=message_data.name,
        email=message_data.email,
        message=message_data.message
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    return new_message


@router.get("/", response_model=ContactMessageListResponse)
def get_contact_messages(
    page: int = 1, 
    per_page: int = 20, 
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):
    """Admin endpoint to list contact messages."""
    query = db.query(ContactMessage)
    total = query.count()
    total_pages = (total + per_page - 1) // per_page
    
    messages = query.order_by(desc(ContactMessage.created_at)).offset((page - 1) * per_page).limit(per_page).all()
    
    return {
        "messages": messages,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }


@router.delete("/{message_id}", response_model=dict)
def delete_contact_message(
    message_id: int,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):
    """Admin endpoint to delete a contact message."""
    msg = db.query(ContactMessage).filter(ContactMessage.id == message_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    db.delete(msg)
    db.commit()
    return {"message": "Contact message deleted successfully"}
