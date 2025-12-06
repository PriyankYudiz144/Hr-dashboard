"""
Feedback router endpoints for manager feedback.
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import get_current_user
from apps.auth.models import User, UserRole
from apps.users.models import Employee
from apps.feedback.models import ManagerFeedback
from apps.feedback.schemas import (
    FeedbackCreateSchema,
    FeedbackUpdateSchema
)

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.get("/", response_model=dict)
async def get_feedback(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    employee_id: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all feedback with optional filters."""
    query = db.query(ManagerFeedback)
    
    # Filter by employee if provided
    if employee_id:
        employee = db.query(Employee).filter(Employee.employee_id == employee_id).first()
        if employee:
            query = query.filter(ManagerFeedback.employee_id == employee.id)
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employee not found"
            )
    
    # Role-based filtering
    if current_user.role == UserRole.EMPLOYEE:
        # Employees can only see feedback about themselves
        employee = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if employee:
            query = query.filter(ManagerFeedback.employee_id == employee.id)
        else:
            query = query.filter(False)  # No feedback if no employee record
    elif current_user.role == UserRole.MANAGER:
        # Managers can see feedback they created
        query = query.filter(ManagerFeedback.manager_id == current_user.id)
    
    # Get total count
    total = query.count()
    
    # Get paginated results
    feedbacks = query.order_by(ManagerFeedback.created_at.desc()).offset(skip).limit(limit).all()
    
    feedbacks_data = []
    for feedback in feedbacks:
        employee = db.query(Employee).filter(Employee.id == feedback.employee_id).first()
        manager = db.query(User).filter(User.id == feedback.manager_id).first()
        
        feedback_data = {
            "id": feedback.id,
            "feedback": feedback.feedback,
            "rating": feedback.rating,
            "created_at": feedback.created_at.isoformat() if feedback.created_at else None,
            "updated_at": feedback.updated_at.isoformat() if feedback.updated_at else None,
            "employee": {
                "employee_id": employee.employee_id if employee else None,
                "name": employee.user.full_name if employee and employee.user else None
            },
            "manager": {
                "id": manager.id if manager else None,
                "name": manager.full_name if manager else None
            }
        }
        
        feedbacks_data.append(feedback_data)
    
    return {
        "success": True,
        "data": {
            "feedback": feedbacks_data,
            "total": total,
            "skip": skip,
            "limit": limit
        }
    }


@router.post("/", response_model=dict)
async def create_feedback(
    data: FeedbackCreateSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create feedback (Managers and above only)."""
    # Only managers and above can create feedback
    if current_user.role not in [UserRole.ADMIN, UserRole.HR, UserRole.MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only managers and above can create feedback"
        )
    
    # Find employee
    employee = db.query(Employee).filter(Employee.employee_id == data.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Validate rating if provided
    if data.rating is not None and (data.rating < 1 or data.rating > 5):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rating must be between 1 and 5"
        )
    
    # Create feedback
    feedback = ManagerFeedback(
        employee_id=employee.id,
        manager_id=current_user.id,
        feedback=data.feedback,
        rating=data.rating
    )
    
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    
    return {
        "success": True,
        "message": "Feedback created successfully",
        "data": {
            "id": feedback.id,
            "employee_id": data.employee_id,
            "feedback": feedback.feedback,
            "rating": feedback.rating,
            "created_at": feedback.created_at.isoformat() if feedback.created_at else None
        }
    }


@router.get("/{feedback_id}", response_model=dict)
async def get_feedback_by_id(
    feedback_id: int = Path(..., description="Feedback ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get feedback by ID."""
    feedback = db.query(ManagerFeedback).filter(ManagerFeedback.id == feedback_id).first()
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found"
        )
    
    # Check access permissions
    employee = db.query(Employee).filter(Employee.id == feedback.employee_id).first()
    if current_user.role == UserRole.EMPLOYEE:
        if not employee or employee.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    elif current_user.role == UserRole.MANAGER:
        if feedback.manager_id != current_user.id:
            # Check if employee reports to this manager
            if not employee or employee.reporting_manager_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied"
                )
    
    employee_obj = db.query(Employee).filter(Employee.id == feedback.employee_id).first()
    manager = db.query(User).filter(User.id == feedback.manager_id).first()
    
    feedback_data = {
        "id": feedback.id,
        "feedback": feedback.feedback,
        "rating": feedback.rating,
        "created_at": feedback.created_at.isoformat() if feedback.created_at else None,
        "updated_at": feedback.updated_at.isoformat() if feedback.updated_at else None,
        "employee": {
            "id": employee_obj.id if employee_obj else None,
            "employee_id": employee_obj.employee_id if employee_obj else None,
            "name": employee_obj.user.full_name if employee_obj and employee_obj.user else None
        },
        "manager": {
            "id": manager.id if manager else None,
            "name": manager.full_name if manager else None,
            "email": manager.email if manager else None
        }
    }
    
    return {
        "success": True,
        "data": feedback_data
    }


@router.put("/{feedback_id}", response_model=dict)
async def update_feedback(
    feedback_id: int = Path(..., description="Feedback ID"),
    data: FeedbackUpdateSchema = ...,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update feedback."""
    feedback = db.query(ManagerFeedback).filter(ManagerFeedback.id == feedback_id).first()
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found"
        )
    
    # Only the creator, HR, or Admin can update
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        if feedback.manager_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the feedback creator, HR, or Admin can update feedback"
            )
    
    # Update fields
    if data.feedback is not None:
        feedback.feedback = data.feedback
    
    if data.rating is not None:
        if data.rating < 1 or data.rating > 5:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Rating must be between 1 and 5"
            )
        feedback.rating = data.rating
    
    db.commit()
    db.refresh(feedback)
    
    return {
        "success": True,
        "message": "Feedback updated successfully",
        "data": {
            "id": feedback.id,
            "feedback": feedback.feedback,
            "rating": feedback.rating,
            "updated_at": feedback.updated_at.isoformat() if feedback.updated_at else None
        }
    }


@router.delete("/{feedback_id}", response_model=dict)
async def delete_feedback(
    feedback_id: int = Path(..., description="Feedback ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete feedback."""
    feedback = db.query(ManagerFeedback).filter(ManagerFeedback.id == feedback_id).first()
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found"
        )
    
    # Only the creator, HR, or Admin can delete
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        if feedback.manager_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the feedback creator, HR, or Admin can delete feedback"
            )
    
    db.delete(feedback)
    db.commit()
    
    return {
        "success": True,
        "message": "Feedback deleted successfully",
        "data": None
    }
