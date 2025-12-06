"""
Meetings router endpoints for meeting management.
"""
from typing import Optional, List
from datetime import date, time
import enum
from fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from core.database import get_db
from core.security import get_current_user
from apps.auth.models import User, UserRole
from apps.users.models import Employee
from apps.meetings.models import Meeting, MeetingCategory, HRConfidentialNote
from apps.meetings.schemas import (
    MeetingCreateSchema,
    MeetingUpdateSchema,
    MeetingCreateFullSchema,
    MeetingCategoryCreateSchema,
    MeetingCategoryUpdateSchema,
    ConfidentialNoteCreateSchema,
    ConfidentialNoteUpdateSchema
)

router = APIRouter(prefix="/meetings", tags=["meetings"])


# Meeting Category Enum (for validation)
class MeetingCategoryEnum(str, enum.Enum):
    """Meeting category enumeration."""
    BEHAVIOUR = "behaviour"
    PERFORMANCE = "performance"
    ATTENDANCE = "attendance"
    TIMESHEET = "timesheet"
    CLIENT_ISSUE = "client_issue"
    PEER_COMPLAINT = "peer_complaint"
    COUNSELLING = "counselling"
    OTHER = "other"


# Meeting Category Endpoints
@router.post("/categories", response_model=dict)
async def create_meeting_category(
    data: MeetingCategoryCreateSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new meeting category (Admin and HR only)."""
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin and HR can create categories"
        )
    
    # Check if category already exists
    existing = db.query(MeetingCategory).filter(MeetingCategory.name == data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category already exists"
        )
    
    category = MeetingCategory(
        name=data.name,
        description=data.description
    )
    
    db.add(category)
    db.commit()
    db.refresh(category)
    
    return {
        "success": True,
        "message": "Category created successfully",
        "data": {
            "id": category.id,
            "name": category.name,
            "description": category.description
        }
    }


@router.get("/categories", response_model=dict)
async def get_meeting_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all meeting categories."""
    categories = db.query(MeetingCategory).all()
    
    categories_data = [
        {
            "id": cat.id,
            "name": cat.name,
            "description": cat.description,
            "created_at": cat.created_at.isoformat() if cat.created_at else None
        }
        for cat in categories
    ]
    
    return {
        "success": True,
        "data": categories_data
    }


@router.put("/categories/{category_id}", response_model=dict)
async def update_meeting_category(
    category_id: int = Path(..., description="Category ID"),
    data: MeetingCategoryUpdateSchema = ...,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update meeting category (Admin and HR only)."""
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin and HR can update categories"
        )
    
    category = db.query(MeetingCategory).filter(MeetingCategory.id == category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    if data.name is not None:
        # Check if new name is already taken
        existing = db.query(MeetingCategory).filter(
            MeetingCategory.name == data.name,
            MeetingCategory.id != category_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category name already exists"
            )
        category.name = data.name
    
    if data.description is not None:
        category.description = data.description
    
    db.commit()
    db.refresh(category)
    
    return {
        "success": True,
        "message": "Category updated successfully",
        "data": {
            "id": category.id,
            "name": category.name,
            "description": category.description
        }
    }


@router.delete("/categories/{category_id}", response_model=dict)
async def delete_meeting_category(
    category_id: int = Path(..., description="Category ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete meeting category (Admin and HR only)."""
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin and HR can delete categories"
        )
    
    category = db.query(MeetingCategory).filter(MeetingCategory.id == category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Check if category is used in meetings
    meetings_count = db.query(Meeting).filter(Meeting.category_id == category_id).count()
    if meetings_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete category. It is used in {meetings_count} meeting(s)"
        )
    
    db.delete(category)
    db.commit()
    
    return {
        "success": True,
        "message": "Category deleted successfully",
        "data": None
    }


@router.post("/", response_model=dict)
async def create_meeting_full(
    data: MeetingCreateFullSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new meeting with full details."""
    # Find employee by employee_id
    employee = db.query(Employee).filter(Employee.employee_id == data.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Get or create category
    category = None
    if data.category:
        category = db.query(MeetingCategory).filter(MeetingCategory.name == data.category).first()
        if not category:
            category = MeetingCategory(name=data.category)
            db.add(category)
            db.flush()
    
    # Parse dates
    meeting_date = date.today()
    if data.meeting_date:
        try:
            meeting_date = date.fromisoformat(data.meeting_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid meeting_date format. Use YYYY-MM-DD"
            )
    
    meeting_time_obj = None
    if data.meeting_time:
        try:
            meeting_time_obj = time.fromisoformat(data.meeting_time)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid meeting_time format. Use HH:MM:SS"
            )
    
    follow_up_date = None
    if data.follow_up_date:
        try:
            follow_up_date = date.fromisoformat(data.follow_up_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid follow_up_date format. Use YYYY-MM-DD"
            )
    
    # Create meeting
    title = data.title or f"Meeting with {employee.user.full_name if employee.user else 'Employee'}"
    meeting = Meeting(
        title=title,
        description=data.description,
        summary=data.summary,
        talking_points=data.talking_points,
        decisions=data.decisions,
        tags=data.tags,
        severity=data.severity,
        follow_up_date=follow_up_date,
        category_id=category.id if category else None,
        employee_id=employee.id,
        meeting_date=meeting_date,
        meeting_time=meeting_time_obj,
        location=data.location,
        status=data.status or "scheduled"
    )
    
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    
    return {
        "success": True,
        "message": "Meeting created successfully",
        "data": {
            "id": meeting.id,
            "title": meeting.title,
            "summary": meeting.summary,
            "employee_id": data.employee_id,
            "status": meeting.status,
            "created_at": meeting.created_at.isoformat() if meeting.created_at else None
        }
    }


@router.get("/", response_model=dict)
async def get_meetings_list(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    employee_id: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all meetings with filters (alternative route)."""
    return await get_meetings(
        skip=skip,
        limit=limit,
        status=status,
        employee_id=employee_id,
        current_user=current_user,
        db=db
    )


@router.post("/create_meeting", response_model=dict)
async def create_meeting(
    data: MeetingCreateSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new meeting."""
    # Find employee by employee_id
    employee = db.query(Employee).filter(Employee.employee_id == data.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Get or create category
    category = None
    if data.category:
        category = db.query(MeetingCategory).filter(MeetingCategory.name == data.category).first()
        if not category:
            category = MeetingCategory(name=data.category)
            db.add(category)
            db.flush()
    
    # Parse follow_up_date
    follow_up_date = None
    if data.follow_up_date:
        try:
            follow_up_date = date.fromisoformat(data.follow_up_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid follow_up_date format. Use YYYY-MM-DD"
            )
    
    # Create meeting
    meeting = Meeting(
        title=f"Meeting with {employee.user.full_name if employee.user else 'Employee'}",
        summary=data.summary,
        talking_points=data.talking_points,
        decisions=data.decisions,
        follow_up_date=follow_up_date,
        category_id=category.id if category else None,
        employee_id=employee.id,
        meeting_date=date.today(),
        status="scheduled"
    )
    
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    
    return {
        "success": True,
        "message": "Meeting created successfully",
        "data": {
            "id": meeting.id,
            "title": meeting.title,
            "summary": meeting.summary,
            "employee_id": data.employee_id,
            "status": meeting.status,
            "created_at": meeting.created_at.isoformat() if meeting.created_at else None
        }
    }


@router.get("/get_meetings", response_model=dict)
async def get_meetings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None),
    employee_id: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all meetings with filters."""
    query = db.query(Meeting)
    
    # Filter by status
    if status:
        query = query.filter(Meeting.status == status)
    
    # Filter by employee
    if employee_id:
        employee = db.query(Employee).filter(Employee.employee_id == employee_id).first()
        if employee:
            query = query.filter(Meeting.employee_id == employee.id)
    
    # Role-based filtering
    if current_user.role == UserRole.EMPLOYEE:
        # Employees can only see their own meetings
        employee = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if employee:
            query = query.filter(Meeting.employee_id == employee.id)
        else:
            query = query.filter(False)  # No meetings if no employee record
    elif current_user.role == UserRole.MANAGER:
        # Managers can see meetings of their direct reports
        employee = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if employee:
            # Get employees reporting to this manager
            reportees = db.query(Employee).filter(
                Employee.reporting_manager_id == current_user.id
            ).all()
            reportee_ids = [e.id for e in reportees]
            if reportee_ids:
                query = query.filter(Meeting.employee_id.in_(reportee_ids))
            else:
                query = query.filter(False)
    
    # Get total count
    total = query.count()
    
    # Get paginated results
    meetings = query.order_by(Meeting.meeting_date.desc(), Meeting.created_at.desc()).offset(skip).limit(limit).all()
    
    meetings_data = []
    for meeting in meetings:
        employee = db.query(Employee).filter(Employee.id == meeting.employee_id).first()
        meeting_data = {
            "id": meeting.id,
            "title": meeting.title,
            "summary": meeting.summary,
            "talking_points": meeting.talking_points,
            "decisions": meeting.decisions,
            "tags": meeting.tags,
            "severity": meeting.severity,
            "status": meeting.status,
            "meeting_date": meeting.meeting_date.isoformat() if meeting.meeting_date else None,
            "meeting_time": meeting.meeting_time.isoformat() if meeting.meeting_time else None,
            "follow_up_date": meeting.follow_up_date.isoformat() if meeting.follow_up_date else None,
            "location": meeting.location,
            "created_at": meeting.created_at.isoformat() if meeting.created_at else None,
            "employee": {
                "employee_id": employee.employee_id if employee else None,
                "name": employee.user.full_name if employee and employee.user else None
            }
        }
        
        if meeting.category:
            meeting_data["category"] = {
                "id": meeting.category.id,
                "name": meeting.category.name
            }
        
        meetings_data.append(meeting_data)
    
    return {
        "success": True,
        "data": {
            "meetings": meetings_data,
            "total": total,
            "skip": skip,
            "limit": limit
        }
    }


@router.get("/get_meeting/{meeting_id}", response_model=dict)
async def get_meeting(
    meeting_id: int = Path(..., description="Meeting ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get meeting by ID."""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    # Check access permissions
    employee = db.query(Employee).filter(Employee.id == meeting.employee_id).first()
    if current_user.role == UserRole.EMPLOYEE:
        if not employee or employee.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    meeting_data = {
        "id": meeting.id,
        "title": meeting.title,
        "description": meeting.description,
        "summary": meeting.summary,
        "talking_points": meeting.talking_points,
        "decisions": meeting.decisions,
        "tags": meeting.tags,
        "severity": meeting.severity,
        "status": meeting.status,
        "meeting_date": meeting.meeting_date.isoformat() if meeting.meeting_date else None,
        "meeting_time": meeting.meeting_time.isoformat() if meeting.meeting_time else None,
        "follow_up_date": meeting.follow_up_date.isoformat() if meeting.follow_up_date else None,
        "location": meeting.location,
        "created_at": meeting.created_at.isoformat() if meeting.created_at else None,
        "updated_at": meeting.updated_at.isoformat() if meeting.updated_at else None
    }
    
    if meeting.category:
        meeting_data["category"] = {
            "id": meeting.category.id,
            "name": meeting.category.name,
            "description": meeting.category.description
        }
    
    if employee:
        meeting_data["employee"] = {
            "id": employee.id,
            "employee_id": employee.employee_id,
            "name": employee.user.full_name if employee.user else None
        }
    
    # Include HR notes if user is HR or Admin
    if current_user.role in [UserRole.HR, UserRole.ADMIN]:
        hr_notes = db.query(HRConfidentialNote).filter(
            HRConfidentialNote.meeting_id == meeting_id
        ).all()
        meeting_data["hr_notes"] = [
            {
                "id": note.id,
                "note": note.note,
                "created_at": note.created_at.isoformat() if note.created_at else None
            }
            for note in hr_notes
        ]
    
    return {
        "success": True,
        "data": meeting_data
    }


@router.put("/update_meeting/{meeting_id}", response_model=dict)
async def update_meeting(
    meeting_id: int = Path(..., description="Meeting ID"),
    data: MeetingUpdateSchema = ...,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update meeting."""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    # Check permissions
    employee = db.query(Employee).filter(Employee.id == meeting.employee_id).first()
    if current_user.role == UserRole.EMPLOYEE:
        if not employee or employee.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    # Update fields
    if data.category is not None:
        category = db.query(MeetingCategory).filter(MeetingCategory.name == data.category).first()
        if not category:
            category = MeetingCategory(name=data.category)
            db.add(category)
            db.flush()
        meeting.category_id = category.id
    
    if data.summary is not None:
        meeting.summary = data.summary
    
    if data.talking_points is not None:
        meeting.talking_points = data.talking_points
    
    if data.decisions is not None:
        meeting.decisions = data.decisions
    
    if data.tags is not None:
        meeting.tags = data.tags
    
    if data.status is not None:
        meeting.status = data.status
    
    if data.severity is not None:
        meeting.severity = data.severity
    
    if data.date is not None:
        try:
            meeting.meeting_date = date.fromisoformat(data.date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date format. Use YYYY-MM-DD"
            )
    
    if data.time is not None:
        try:
            time_obj = time.fromisoformat(data.time)
            meeting.meeting_time = time_obj
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid time format. Use HH:MM:SS"
            )
    
    if data.follow_up_date is not None:
        try:
            meeting.follow_up_date = date.fromisoformat(data.follow_up_date)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid follow_up_date format. Use YYYY-MM-DD"
            )
    
    db.commit()
    db.refresh(meeting)
    
    return {
        "success": True,
        "message": "Meeting updated successfully",
        "data": {
            "id": meeting.id,
            "status": meeting.status,
            "updated_at": meeting.updated_at.isoformat() if meeting.updated_at else None
        }
    }


@router.delete("/delete_meeting/{meeting_id}", response_model=dict)
async def delete_meeting(
    meeting_id: int = Path(..., description="Meeting ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete meeting."""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    # Only HR and Admin can delete meetings
    if current_user.role not in [UserRole.HR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only HR and Admin can delete meetings"
        )
    
    db.delete(meeting)
    db.commit()
    
    return {
        "success": True,
        "message": "Meeting deleted successfully",
        "data": None
    }


@router.post("/add_confidential_note/{meeting_id}", response_model=dict)
async def add_confidential_note(
    meeting_id: int = Path(..., description="Meeting ID"),
    data: ConfidentialNoteCreateSchema = ...,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add confidential note to meeting (HR and Admin only)."""
    # Only HR and Admin can add confidential notes
    if current_user.role not in [UserRole.HR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only HR and Admin can add confidential notes"
        )
    
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting not found"
        )
    
    # Get employee from meeting
    employee = db.query(Employee).filter(Employee.id == meeting.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found for this meeting"
        )
    
    # Create confidential note
    note = HRConfidentialNote(
        meeting_id=meeting_id,
        employee_id=employee.id,
        note=data.note,
        severity=data.severity,
        created_by=current_user.id
    )
    
    db.add(note)
    db.commit()
    db.refresh(note)
    
    return {
        "success": True,
        "message": "Confidential note added successfully",
        "data": {
            "id": note.id,
            "note": note.note,
            "severity": note.severity,
            "created_at": note.created_at.isoformat() if note.created_at else None
        }
    }


# Confidential Notes Endpoints (standalone)
@router.post("/confidential-notes", response_model=dict)
async def create_confidential_note(
    data: ConfidentialNoteCreateSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new HR confidential note (HR and Admin only)."""
    if current_user.role not in [UserRole.HR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only HR and Admin can create confidential notes"
        )
    
    # Find employee
    employee = db.query(Employee).filter(Employee.employee_id == data.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Create confidential note
    note = HRConfidentialNote(
        employee_id=employee.id,
        note=data.note,
        severity=data.severity,
        created_by=current_user.id
    )
    
    db.add(note)
    db.commit()
    db.refresh(note)
    
    return {
        "success": True,
        "message": "Confidential note created successfully",
        "data": {
            "id": note.id,
            "employee_id": data.employee_id,
            "note": note.note,
            "severity": note.severity,
            "created_at": note.created_at.isoformat() if note.created_at else None
        }
    }


@router.get("/confidential-notes", response_model=dict)
async def get_confidential_notes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    employee_id: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all confidential notes (HR and Admin only)."""
    if current_user.role not in [UserRole.HR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only HR and Admin can view confidential notes"
        )
    
    query = db.query(HRConfidentialNote)
    
    # Filter by employee
    if employee_id:
        employee = db.query(Employee).filter(Employee.employee_id == employee_id).first()
        if employee:
            query = query.filter(HRConfidentialNote.employee_id == employee.id)
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employee not found"
            )
    
    # Filter by severity
    if severity:
        query = query.filter(HRConfidentialNote.severity == severity)
    
    # Get total count
    total = query.count()
    
    # Get paginated results
    notes = query.order_by(HRConfidentialNote.created_at.desc()).offset(skip).limit(limit).all()
    
    notes_data = []
    for note in notes:
        employee = db.query(Employee).filter(Employee.id == note.employee_id).first() if note.employee_id else None
        creator = db.query(User).filter(User.id == note.created_by).first()
        
        note_data = {
            "id": note.id,
            "note": note.note,
            "severity": note.severity,
            "created_at": note.created_at.isoformat() if note.created_at else None,
            "updated_at": note.updated_at.isoformat() if note.updated_at else None,
            "created_by": {
                "id": creator.id if creator else None,
                "name": creator.full_name if creator else None
            }
        }
        
        if employee:
            note_data["employee"] = {
                "employee_id": employee.employee_id,
                "name": employee.user.full_name if employee.user else None
            }
        
        if note.meeting_id:
            note_data["meeting_id"] = note.meeting_id
        
        notes_data.append(note_data)
    
    return {
        "success": True,
        "data": {
            "notes": notes_data,
            "total": total,
            "skip": skip,
            "limit": limit
        }
    }


@router.get("/confidential-notes/{note_id}", response_model=dict)
async def get_confidential_note(
    note_id: int = Path(..., description="Note ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get confidential note by ID (HR and Admin only)."""
    if current_user.role not in [UserRole.HR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only HR and Admin can view confidential notes"
        )
    
    note = db.query(HRConfidentialNote).filter(HRConfidentialNote.id == note_id).first()
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Confidential note not found"
        )
    
    employee = db.query(Employee).filter(Employee.id == note.employee_id).first() if note.employee_id else None
    creator = db.query(User).filter(User.id == note.created_by).first()
    
    note_data = {
        "id": note.id,
        "note": note.note,
        "severity": note.severity,
        "created_at": note.created_at.isoformat() if note.created_at else None,
        "updated_at": note.updated_at.isoformat() if note.updated_at else None,
        "created_by": {
            "id": creator.id if creator else None,
            "name": creator.full_name if creator else None,
            "email": creator.email if creator else None
        }
    }
    
    if employee:
        note_data["employee"] = {
            "id": employee.id,
            "employee_id": employee.employee_id,
            "name": employee.user.full_name if employee.user else None
        }
    
    if note.meeting_id:
        note_data["meeting_id"] = note.meeting_id
    
    return {
        "success": True,
        "data": note_data
    }


@router.put("/confidential-notes/{note_id}", response_model=dict)
async def update_confidential_note(
    note_id: int = Path(..., description="Note ID"),
    data: ConfidentialNoteUpdateSchema = ...,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update confidential note (HR and Admin only)."""
    if current_user.role not in [UserRole.HR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only HR and Admin can update confidential notes"
        )
    
    note = db.query(HRConfidentialNote).filter(HRConfidentialNote.id == note_id).first()
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Confidential note not found"
        )
    
    if data.note is not None:
        note.note = data.note
    
    if data.severity is not None:
        note.severity = data.severity
    
    db.commit()
    db.refresh(note)
    
    return {
        "success": True,
        "message": "Confidential note updated successfully",
        "data": {
            "id": note.id,
            "note": note.note,
            "severity": note.severity,
            "updated_at": note.updated_at.isoformat() if note.updated_at else None
        }
    }


@router.delete("/confidential-notes/{note_id}", response_model=dict)
async def delete_confidential_note(
    note_id: int = Path(..., description="Note ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete confidential note (HR and Admin only)."""
    if current_user.role not in [UserRole.HR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only HR and Admin can delete confidential notes"
        )
    
    note = db.query(HRConfidentialNote).filter(HRConfidentialNote.id == note_id).first()
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Confidential note not found"
        )
    
    db.delete(note)
    db.commit()
    
    return {
        "success": True,
        "message": "Confidential note deleted successfully",
        "data": None
    }


@router.get("/employee/{employee_id}", response_model=dict)
async def get_employee_meetings(
    employee_id: str = Path(..., description="Employee ID"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get meetings for a specific employee."""
    employee = db.query(Employee).filter(Employee.employee_id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Check access permissions
    if current_user.role == UserRole.EMPLOYEE:
        if employee.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    # Get meetings
    query = db.query(Meeting).filter(Meeting.employee_id == employee.id)
    total = query.count()
    meetings = query.order_by(Meeting.meeting_date.desc()).offset(skip).limit(limit).all()
    
    meetings_data = []
    for meeting in meetings:
        meeting_data = {
            "id": meeting.id,
            "title": meeting.title,
            "summary": meeting.summary,
            "status": meeting.status,
            "meeting_date": meeting.meeting_date.isoformat() if meeting.meeting_date else None,
            "created_at": meeting.created_at.isoformat() if meeting.created_at else None
        }
        
        if meeting.category:
            meeting_data["category"] = meeting.category.name
        
        meetings_data.append(meeting_data)
    
    return {
        "success": True,
        "data": {
            "meetings": meetings_data,
            "total": total,
            "skip": skip,
            "limit": limit
        }
    }
