"""
Attachments router endpoints for file management.
"""
import os
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Path, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pathlib import Path as PathLib

from core.database import get_db
from core.config import settings
from core.security import get_current_user
from apps.auth.models import User, UserRole
from apps.attachments.models import Attachment

router = APIRouter(prefix="/attachments", tags=["attachments"])

# Create uploads directory if it doesn't exist
UPLOAD_DIR = PathLib("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


def get_file_size(file_path: str) -> int:
    """Get file size in bytes."""
    try:
        return os.path.getsize(file_path)
    except OSError:
        return 0


def get_file_type(filename: str) -> str:
    """Get file type from filename extension."""
    return PathLib(filename).suffix.lower().lstrip('.')


@router.get("/", response_model=dict)
async def get_attachments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    related_entity_type: Optional[str] = Query(None),
    related_entity_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all attachments with optional filters."""
    query = db.query(Attachment)
    
    # Filter by entity type
    if related_entity_type:
        query = query.filter(Attachment.related_entity_type == related_entity_type)
    
    # Filter by entity ID
    if related_entity_id is not None:
        query = query.filter(Attachment.related_entity_id == related_entity_id)
    
    # Role-based filtering - employees can only see their own uploads
    if current_user.role == UserRole.EMPLOYEE:
        query = query.filter(Attachment.uploaded_by == current_user.id)
    
    # Get total count
    total = query.count()
    
    # Get paginated results
    attachments = query.order_by(Attachment.created_at.desc()).offset(skip).limit(limit).all()
    
    attachments_data = []
    for attachment in attachments:
        uploader = db.query(User).filter(User.id == attachment.uploaded_by).first()
        
        attachment_data = {
            "id": attachment.id,
            "filename": attachment.filename,
            "file_type": attachment.file_type,
            "file_size": attachment.file_size,
            "related_entity_type": attachment.related_entity_type,
            "related_entity_id": attachment.related_entity_id,
            "description": attachment.description,
            "created_at": attachment.created_at.isoformat() if attachment.created_at else None,
            "uploaded_by": {
                "id": uploader.id if uploader else None,
                "name": uploader.full_name if uploader else None
            }
        }
        
        attachments_data.append(attachment_data)
    
    return {
        "success": True,
        "data": {
            "attachments": attachments_data,
            "total": total,
            "skip": skip,
            "limit": limit
        }
    }


@router.post("/upload", response_model=dict)
async def upload_file(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    related_entity_type: Optional[str] = Form(None),
    related_entity_id: Optional[int] = Form(None),
    meeting_id: Optional[int] = Form(None),
    feedback_id: Optional[int] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload a file attachment."""
    # Validate file
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File name is required"
        )
    
    # Generate unique filename
    file_ext = PathLib(file.filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = UPLOAD_DIR / unique_filename
    
    # Determine entity type (prioritize explicit parameters over legacy ones)
    if related_entity_type and related_entity_id is not None:
        # Use explicit parameters
        pass
    elif meeting_id:
        related_entity_type = "meeting"
        related_entity_id = meeting_id
    elif feedback_id:
        related_entity_type = "feedback"
        related_entity_id = feedback_id
    else:
        related_entity_type = None
        related_entity_id = None
    
    # Save file
    try:
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        file_size = get_file_size(str(file_path))
        file_type = get_file_type(file.filename)
        
        # Create attachment record
        attachment = Attachment(
            filename=file.filename,
            file_path=str(file_path),
            file_type=file_type,
            file_size=file_size,
            uploaded_by=current_user.id,
            related_entity_type=related_entity_type,
            related_entity_id=related_entity_id,
            description=description
        )
        
        db.add(attachment)
        db.commit()
        db.refresh(attachment)
        
        return {
            "success": True,
            "message": "File uploaded successfully",
            "data": {
                "id": attachment.id,
                "filename": attachment.filename,
                "file_type": attachment.file_type,
                "file_size": attachment.file_size,
                "created_at": attachment.created_at.isoformat() if attachment.created_at else None
            }
        }
    except Exception as e:
        # Clean up file if database operation fails
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading file: {str(e)}"
        )


@router.get("/{attachment_id}", response_model=dict)
async def get_attachment(
    attachment_id: int = Path(..., description="Attachment ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get attachment details by ID."""
    attachment = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not attachment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attachment not found"
        )
    
    # Check if file exists
    file_path = PathLib(attachment.file_path)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on server"
        )
    
    uploader = db.query(User).filter(User.id == attachment.uploaded_by).first()
    
    attachment_data = {
        "id": attachment.id,
        "filename": attachment.filename,
        "file_type": attachment.file_type,
        "file_size": attachment.file_size,
        "related_entity_type": attachment.related_entity_type,
        "related_entity_id": attachment.related_entity_id,
        "description": attachment.description,
        "created_at": attachment.created_at.isoformat() if attachment.created_at else None,
        "uploaded_by": {
            "id": uploader.id if uploader else None,
            "name": uploader.full_name if uploader else None
        }
    }
    
    return {
        "success": True,
        "data": attachment_data
    }


@router.delete("/{attachment_id}", response_model=dict)
async def delete_attachment(
    attachment_id: int = Path(..., description="Attachment ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete attachment."""
    attachment = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not attachment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attachment not found"
        )
    
    # Only uploader, HR, or Admin can delete
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        if attachment.uploaded_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the uploader, HR, or Admin can delete attachments"
            )
    
    # Delete file from filesystem
    file_path = PathLib(attachment.file_path)
    if file_path.exists():
        try:
            file_path.unlink()
        except Exception as e:
            # Log error but continue with database deletion
            print(f"Error deleting file: {e}")
    
    # Delete database record
    db.delete(attachment)
    db.commit()
    
    return {
        "success": True,
        "message": "Attachment deleted successfully",
        "data": None
    }


@router.get("/{attachment_id}/download")
async def download_file(
    attachment_id: int = Path(..., description="Attachment ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Download attachment file."""
    attachment = db.query(Attachment).filter(Attachment.id == attachment_id).first()
    if not attachment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attachment not found"
        )
    
    file_path = PathLib(attachment.file_path)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on server"
        )
    
    return FileResponse(
        path=str(file_path),
        filename=attachment.filename,
        media_type='application/octet-stream'
    )


@router.get("/meeting/{meeting_id}", response_model=dict)
async def get_meeting_attachments(
    meeting_id: int = Path(..., description="Meeting ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all attachments for a meeting."""
    attachments = db.query(Attachment).filter(
        Attachment.related_entity_type == "meeting",
        Attachment.related_entity_id == meeting_id
    ).all()
    
    attachments_data = []
    for attachment in attachments:
        uploader = db.query(User).filter(User.id == attachment.uploaded_by).first()
        
        attachment_data = {
            "id": attachment.id,
            "filename": attachment.filename,
            "file_type": attachment.file_type,
            "file_size": attachment.file_size,
            "description": attachment.description,
            "created_at": attachment.created_at.isoformat() if attachment.created_at else None,
            "uploaded_by": {
                "id": uploader.id if uploader else None,
                "name": uploader.full_name if uploader else None
            }
        }
        
        attachments_data.append(attachment_data)
    
    return {
        "success": True,
        "data": {
            "attachments": attachments_data,
            "total": len(attachments_data)
        }
    }
