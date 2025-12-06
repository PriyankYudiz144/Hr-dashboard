"""
Admin router endpoints for system administration.
"""
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from core.database import get_db
from core.security import get_current_user
from apps.auth.models import User, UserRole
from apps.users.models import Employee
from apps.meetings.models import Meeting
from apps.feedback.models import ManagerFeedback
from apps.admin.schemas import ConfigUpdateSchema
from apps.services.decorators import admin_only, hr_only

router = APIRouter(prefix="/admin", tags=["admin"])


# In-memory config store (in production, use database or Redis)
_config_store: Dict[str, str] = {
    "system_name": "HR Dashboard",
    "max_file_size": "10485760",  # 10MB in bytes
    "allowed_file_types": "pdf,doc,docx,xls,xlsx,jpg,jpeg,png",
    "meeting_reminder_days": "1",
    "feedback_reminder_days": "7"
}


@router.get("/dashboard-stats", response_model=dict)
async def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard statistics (Admin and HR only)."""
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin and HR can view dashboard statistics"
        )
    
    # Get statistics
    total_users = db.query(func.count(User.id)).filter(User.is_deleted == False).scalar()
    active_users = db.query(func.count(User.id)).filter(
        User.is_active == True,
        User.is_deleted == False
    ).scalar()
    total_employees = db.query(func.count(Employee.id)).scalar()
    total_meetings = db.query(func.count(Meeting.id)).scalar()
    total_feedback = db.query(func.count(ManagerFeedback.id)).scalar()
    
    # Meetings by status
    scheduled_meetings = db.query(func.count(Meeting.id)).filter(Meeting.status == "scheduled").scalar()
    completed_meetings = db.query(func.count(Meeting.id)).filter(Meeting.status == "completed").scalar()
    cancelled_meetings = db.query(func.count(Meeting.id)).filter(Meeting.status == "cancelled").scalar()
    
    # Users by role
    users_by_role = {}
    for role in UserRole:
        count = db.query(func.count(User.id)).filter(
            User.role == role,
            User.is_deleted == False
        ).scalar()
        users_by_role[role.value] = count
    
    # Recent activity (last 7 days)
    from datetime import datetime, timedelta
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_meetings = db.query(func.count(Meeting.id)).filter(
        Meeting.created_at >= seven_days_ago
    ).scalar()
    recent_feedback = db.query(func.count(ManagerFeedback.id)).filter(
        ManagerFeedback.created_at >= seven_days_ago
    ).scalar()
    
    return {
        "success": True,
        "data": {
            "users": {
                "total": total_users,
                "active": active_users,
                "by_role": users_by_role
            },
            "employees": {
                "total": total_employees
            },
            "meetings": {
                "total": total_meetings,
                "scheduled": scheduled_meetings,
                "completed": completed_meetings,
                "cancelled": cancelled_meetings,
                "recent": recent_meetings
            },
            "feedback": {
                "total": total_feedback,
                "recent": recent_feedback
            }
        }
    }


@router.get("/config", response_model=dict)
async def get_configurations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all system configurations (Admin and HR only)."""
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin and HR can view configurations"
        )
    
    return {
        "success": True,
        "data": _config_store
    }


@router.get("/config/{key}", response_model=dict)
async def get_configuration(
    key: str = Path(..., description="Configuration key"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific configuration value (Admin only)."""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin can view configurations"
        )
    
    if key not in _config_store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration key not found"
        )
    
    return {
        "success": True,
        "data": {
            "key": key,
            "value": _config_store[key]
        }
    }


@router.put("/config/{key}", response_model=dict)
async def update_configuration(
    key: str = Path(..., description="Configuration key"),
    data: ConfigUpdateSchema = ...,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a configuration (Admin only)."""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin can update configurations"
        )
    
    if key not in _config_store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration key not found"
        )
    
    _config_store[key] = data.value
    
    return {
        "success": True,
        "message": "Configuration updated successfully",
        "data": {
            "key": key,
            "value": data.value
        }
    }


@router.get("/reports", response_model=dict)
async def get_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get available reports (Admin and HR only)."""
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin and HR can view reports"
        )
    
    # Get report statistics (exclude deleted users)
    total_users = db.query(func.count(User.id)).filter(User.is_deleted == False).scalar()
    total_employees = db.query(func.count(Employee.id)).scalar()
    total_meetings = db.query(func.count(Meeting.id)).scalar()
    total_feedback = db.query(func.count(ManagerFeedback.id)).scalar()
    
    # Active users
    active_users = db.query(func.count(User.id)).filter(
        User.is_active == True,
        User.is_deleted == False
    ).scalar()
    
    # Meetings by status
    scheduled_meetings = db.query(func.count(Meeting.id)).filter(Meeting.status == "scheduled").scalar()
    completed_meetings = db.query(func.count(Meeting.id)).filter(Meeting.status == "completed").scalar()
    cancelled_meetings = db.query(func.count(Meeting.id)).filter(Meeting.status == "cancelled").scalar()
    
    # Users by role (exclude deleted)
    users_by_role = {}
    for role in UserRole:
        count = db.query(func.count(User.id)).filter(
            User.role == role,
            User.is_deleted == False
        ).scalar()
        users_by_role[role.value] = count
    
    reports = [
        {
            "id": 1,
            "name": "User Statistics",
            "type": "user_stats",
            "description": "Overview of user statistics"
        },
        {
            "id": 2,
            "name": "Meeting Statistics",
            "type": "meeting_stats",
            "description": "Overview of meeting statistics"
        },
        {
            "id": 3,
            "name": "Feedback Statistics",
            "type": "feedback_stats",
            "description": "Overview of feedback statistics"
        },
        {
            "id": 4,
            "name": "Employee Report",
            "type": "employee_report",
            "description": "Detailed employee report"
        }
    ]
    
    return {
        "success": True,
        "data": {
            "reports": reports,
            "statistics": {
                "total_users": total_users,
                "active_users": active_users,
                "total_employees": total_employees,
                "total_meetings": total_meetings,
                "total_feedback": total_feedback,
                "meetings": {
                    "scheduled": scheduled_meetings,
                    "completed": completed_meetings,
                    "cancelled": cancelled_meetings
                },
                "users_by_role": users_by_role
            }
        }
    }


@router.get("/reports/{report_id}", response_model=dict)
async def generate_report(
    report_id: int = Path(..., description="Report ID"),
    format: str = Query("json", description="Report format (json, csv)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate a specific report (Admin and HR only)."""
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin and HR can generate reports"
        )
    
    if report_id == 1:  # User Statistics
        users = db.query(User).filter(User.is_deleted == False).all()
        user_data = []
        for user in users:
            employee = db.query(Employee).filter(Employee.user_id == user.id).first()
            user_data.append({
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role.value,
                "is_active": user.is_active,
                "employee_id": employee.employee_id if employee else None,
                "department": employee.department if employee else None,
                "created_at": user.created_at.isoformat() if user.created_at else None
            })
        
        return {
            "success": True,
            "data": {
                "report_type": "user_stats",
                "total": len(user_data),
                "users": user_data
            }
        }
    
    elif report_id == 2:  # Meeting Statistics
        meetings = db.query(Meeting).all()
        meeting_data = []
        for meeting in meetings:
            employee = db.query(Employee).filter(Employee.id == meeting.employee_id).first()
            meeting_data.append({
                "id": meeting.id,
                "title": meeting.title,
                "status": meeting.status,
                "meeting_date": meeting.meeting_date.isoformat() if meeting.meeting_date else None,
                "employee_id": employee.employee_id if employee else None,
                "employee_name": employee.user.full_name if employee and employee.user else None,
                "category": meeting.category.name if meeting.category else None,
                "created_at": meeting.created_at.isoformat() if meeting.created_at else None
            })
        
        return {
            "success": True,
            "data": {
                "report_type": "meeting_stats",
                "total": len(meeting_data),
                "meetings": meeting_data
            }
        }
    
    elif report_id == 3:  # Feedback Statistics
        feedbacks = db.query(ManagerFeedback).all()
        feedback_data = []
        for feedback in feedbacks:
            employee = db.query(Employee).filter(Employee.id == feedback.employee_id).first()
            manager = db.query(User).filter(User.id == feedback.manager_id).first()
            feedback_data.append({
                "id": feedback.id,
                "employee_id": employee.employee_id if employee else None,
                "employee_name": employee.user.full_name if employee and employee.user else None,
                "manager_name": manager.full_name if manager else None,
                "rating": feedback.rating,
                "created_at": feedback.created_at.isoformat() if feedback.created_at else None
            })
        
        return {
            "success": True,
            "data": {
                "report_type": "feedback_stats",
                "total": len(feedback_data),
                "feedback": feedback_data
            }
        }
    
    elif report_id == 4:  # Employee Report
        employees = db.query(Employee).all()
        employee_data = []
        for emp in employees:
            user = db.query(User).filter(User.id == emp.user_id).first()
            # Count meetings
            meeting_count = db.query(func.count(Meeting.id)).filter(
                Meeting.employee_id == emp.id
            ).scalar()
            # Count feedback
            feedback_count = db.query(func.count(ManagerFeedback.id)).filter(
                ManagerFeedback.employee_id == emp.id
            ).scalar()
            
            employee_data.append({
                "id": emp.id,
                "employee_id": emp.employee_id,
                "name": user.full_name if user else None,
                "email": user.email if user else None,
                "department": emp.department,
                "position": emp.position,
                "hire_date": emp.hire_date.isoformat() if emp.hire_date else None,
                "meeting_count": meeting_count,
                "feedback_count": feedback_count,
                "reporting_manager_id": emp.reporting_manager_id,
                "department_head_id": emp.department_head_id
            })
        
        return {
            "success": True,
            "data": {
                "report_type": "employee_report",
                "total": len(employee_data),
                "employees": employee_data
            }
        }
    
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )


@router.get("/reporting-structure", response_model=dict)
async def get_reporting_structure(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get organizational reporting structure (Admin and HR only)."""
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Admin and HR can view reporting structure"
        )
    
    # Get all employees with their reporting relationships
    employees = db.query(Employee).all()
    
    structure = {
        "departments": {},
        "managers": {},
        "hierarchy": []
    }
    
    # Build department structure
    for emp in employees:
        if emp.department:
            if emp.department not in structure["departments"]:
                structure["departments"][emp.department] = []
            
            user = db.query(User).filter(User.id == emp.user_id).first()
            structure["departments"][emp.department].append({
                "employee_id": emp.employee_id,
                "name": user.full_name if user else None,
                "position": emp.position,
                "reporting_manager_id": emp.reporting_manager_id,
                "department_head_id": emp.department_head_id
            })
    
    # Build manager hierarchy
    managers = db.query(User).filter(User.role.in_([UserRole.MANAGER, UserRole.HR, UserRole.ADMIN])).all()
    for manager in managers:
        reportees = db.query(Employee).filter(
            Employee.reporting_manager_id == manager.id
        ).all()
        
        if reportees:
            structure["managers"][manager.id] = {
                "name": manager.full_name,
                "email": manager.email,
                "role": manager.role.value,
                "reportees": [
                    {
                        "employee_id": emp.employee_id,
                        "name": emp.user.full_name if emp.user else None
                    }
                    for emp in reportees
                ]
            }
    
    # Build hierarchy tree
    def build_hierarchy(manager_id: Optional[int] = None, level: int = 0) -> List[Dict]:
        """Recursively build hierarchy tree."""
        employees = db.query(Employee).filter(
            Employee.reporting_manager_id == manager_id
        ).all()
        
        result = []
        for emp in employees:
            user = db.query(User).filter(User.id == emp.user_id).first()
            node = {
                "employee_id": emp.employee_id,
                "name": user.full_name if user else None,
                "role": user.role.value if user else None,
                "level": level,
                "subordinates": build_hierarchy(emp.user_id, level + 1) if user else []
            }
            result.append(node)
        
        return result
    
    structure["hierarchy"] = build_hierarchy()
    
    return {
        "success": True,
        "data": structure
    }
