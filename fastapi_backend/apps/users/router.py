"""
Users router endpoints for user and employee management.
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import get_current_user
from apps.auth.models import User, UserRole
from apps.users.models import Employee
from apps.users.schemas import (
    UpdateRoleAssignedSchema,
    EmployeeCreateSchema,
    EmployeeUpdateSchema
)
from apps.services.user_service import user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=dict)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user profile with employee details."""
    employee = db.query(Employee).filter(Employee.user_id == current_user.id).first()
    
    response_data = {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role.value,
        "is_active": current_user.is_active,
        "is_verified": current_user.is_verified,
        "is_deleted": current_user.is_deleted,
        "role_assigned": current_user.role_assigned,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None
    }
    
    if employee:
        response_data["employee"] = {
            "id": employee.id,
            "employee_id": employee.employee_id,
            "department": employee.department,
            "position": employee.position,
            "hire_date": employee.hire_date.isoformat() if employee.hire_date else None,
            "phone": employee.phone,
            "address": employee.address
        }
    
    return {
        "success": True,
        "data": response_data
    }


@router.get("/get_users", response_model=dict)
async def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    role: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all users with pagination and optional role filter."""
    query = db.query(User).filter(User.is_deleted == False)  # Exclude deleted users
    
    # Filter by role if provided
    if role:
        try:
            role_enum = UserRole(role)
            query = query.filter(User.role == role_enum)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid role"
            )
    
    # Get total count
    total = query.count()
    
    # Get paginated results
    users = query.offset(skip).limit(limit).all()
    
    users_data = []
    for user in users:
        user_data = {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
            "is_active": user.is_active,
            "is_verified": user.is_verified,
            "is_deleted": user.is_deleted,
            "role_assigned": user.role_assigned,
            "created_at": user.created_at.isoformat() if user.created_at else None
        }
        
        # Include employee details if exists
        employee = db.query(Employee).filter(Employee.user_id == user.id).first()
        if employee:
            user_data["employee"] = {
                "employee_id": employee.employee_id,
                "department": employee.department,
                "position": employee.position
            }
        
        users_data.append(user_data)
    
    return {
        "success": True,
        "data": {
            "users": users_data,
            "total": total,
            "skip": skip,
            "limit": limit
        }
    }


@router.get("/get_user_by_reporting_manager_id", response_model=dict)
async def get_user_by_reporting_manager_id(
    reporting_manager_id: int = Query(..., description="Reporting manager user ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get users by reporting manager ID."""
    employees = db.query(Employee).filter(
        Employee.reporting_manager_id == reporting_manager_id
    ).all()
    
    users_data = []
    for employee in employees:
        user = db.query(User).filter(User.id == employee.user_id).first()
        if user:
            users_data.append({
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role.value,
                "employee": {
                    "employee_id": employee.employee_id,
                    "department": employee.department,
                    "position": employee.position
                }
            })
    
    return {
        "success": True,
        "data": users_data
    }


@router.get("/get_user_by_department_head_id", response_model=dict)
async def get_user_by_department_head_id(
    department_head_id: int = Query(..., description="Department head user ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get users by department head ID."""
    employees = db.query(Employee).filter(
        Employee.department_head_id == department_head_id
    ).all()
    
    users_data = []
    for employee in employees:
        user = db.query(User).filter(User.id == employee.user_id).first()
        if user:
            users_data.append({
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role.value,
                "employee": {
                    "employee_id": employee.employee_id,
                    "department": employee.department,
                    "position": employee.position
                }
            })
    
    return {
        "success": True,
        "data": users_data
    }


@router.get("/{user_id}", response_model=dict)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user by ID."""
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_data = {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.value,
        "is_active": user.is_active,
        "is_verified": user.is_verified,
        "is_deleted": user.is_deleted,
        "role_assigned": user.role_assigned,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "updated_at": user.updated_at.isoformat() if user.updated_at else None
    }
    
    # Include employee details if exists
    employee = db.query(Employee).filter(Employee.user_id == user.id).first()
    if employee:
        user_data["employee"] = {
            "id": employee.id,
            "employee_id": employee.employee_id,
            "department": employee.department,
            "position": employee.position,
            "hire_date": employee.hire_date.isoformat() if employee.hire_date else None,
            "phone": employee.phone,
            "address": employee.address,
            "reporting_manager_id": employee.reporting_manager_id,
            "department_head_id": employee.department_head_id,
            "hr_id": employee.hr_id
        }
    
    return {
        "success": True,
        "data": user_data
    }


@router.delete("/{user_id}", response_model=dict)
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete user (soft delete)."""
    # Only admin can delete users
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can delete users"
        )
    
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent self-deletion
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    # Soft delete
    user.is_deleted = True
    user.is_active = False
    db.commit()
    db.refresh(user)
    
    return {
        "success": True,
        "message": "User deleted successfully",
        "data": None
    }


@router.post("/create_employee", response_model=dict)
async def create_employee(
    data: EmployeeCreateSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create employee record (Admin and HR only)."""
    # Only admin and HR can create employees
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin and HR can create employees"
        )
    
    # Check if user exists
    user = user_service.get_user_by_id(db, data.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if employee already exists for this user
    existing_employee = db.query(Employee).filter(Employee.user_id == data.user_id).first()
    if existing_employee:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Employee record already exists for this user"
        )
    
    # Check if employee_id is already taken
    existing_emp_id = db.query(Employee).filter(Employee.employee_id == data.employee_id).first()
    if existing_emp_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Employee ID already exists"
        )
    
    # Parse hire_date
    hire_date = None
    if data.hire_date:
        try:
            from datetime import datetime
            hire_date = datetime.fromisoformat(data.hire_date).date()
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid hire_date format. Use YYYY-MM-DD"
            )
    
    # Validate manager assignments
    if data.reporting_manager_id:
        manager = user_service.get_user_by_id(db, data.reporting_manager_id)
        if not manager:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reporting manager not found"
            )
    
    if data.department_head_id:
        dept_head = user_service.get_user_by_id(db, data.department_head_id)
        if not dept_head:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department head not found"
            )
    
    if data.hr_id:
        hr = user_service.get_user_by_id(db, data.hr_id)
        if not hr:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="HR not found"
            )
        if hr.role != UserRole.HR:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assigned user is not an HR"
            )
    
    # Create employee
    employee = Employee(
        user_id=data.user_id,
        employee_id=data.employee_id,
        department=data.department,
        position=data.position,
        hire_date=hire_date,
        phone=data.phone,
        address=data.address,
        reporting_manager_id=data.reporting_manager_id,
        department_head_id=data.department_head_id,
        hr_id=data.hr_id
    )
    
    db.add(employee)
    db.commit()
    db.refresh(employee)
    
    return {
        "success": True,
        "message": "Employee created successfully",
        "data": {
            "id": employee.id,
            "user_id": employee.user_id,
            "employee_id": employee.employee_id,
            "department": employee.department,
            "position": employee.position
        }
    }


@router.put("/{user_id}/update_employee", response_model=dict)
async def update_employee(
    user_id: int = Path(..., description="User ID"),
    data: EmployeeUpdateSchema = ...,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update employee record (Admin and HR only)."""
    # Only admin and HR can update employees
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin and HR can update employees"
        )
    
    # Get employee
    employee = db.query(Employee).filter(Employee.user_id == user_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Update fields
    if data.employee_id is not None:
        # Check if new employee_id is already taken
        existing = db.query(Employee).filter(
            Employee.employee_id == data.employee_id,
            Employee.id != employee.id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Employee ID already exists"
            )
        employee.employee_id = data.employee_id
    
    if data.department is not None:
        employee.department = data.department
    
    if data.position is not None:
        employee.position = data.position
    
    if data.hire_date is not None:
        try:
            from datetime import datetime
            employee.hire_date = datetime.fromisoformat(data.hire_date).date()
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid hire_date format. Use YYYY-MM-DD"
            )
    
    if data.phone is not None:
        employee.phone = data.phone
    
    if data.address is not None:
        employee.address = data.address
    
    if data.reporting_manager_id is not None:
        manager = user_service.get_user_by_id(db, data.reporting_manager_id)
        if not manager:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reporting manager not found"
            )
        employee.reporting_manager_id = data.reporting_manager_id
    
    if data.department_head_id is not None:
        dept_head = user_service.get_user_by_id(db, data.department_head_id)
        if not dept_head:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department head not found"
            )
        employee.department_head_id = data.department_head_id
    
    if data.hr_id is not None:
        hr = user_service.get_user_by_id(db, data.hr_id)
        if not hr:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="HR not found"
            )
        if hr.role != UserRole.HR:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assigned user is not an HR"
            )
        employee.hr_id = data.hr_id
    
    db.commit()
    db.refresh(employee)
    
    return {
        "success": True,
        "message": "Employee updated successfully",
        "data": {
            "id": employee.id,
            "employee_id": employee.employee_id,
            "department": employee.department,
            "position": employee.position,
            "updated_at": employee.updated_at.isoformat() if employee.updated_at else None
        }
    }


@router.put("/update_role_assigned", response_model=dict)
async def update_role_assigned(
    data: UpdateRoleAssignedSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user role and assigned managers."""
    # Only admin and HR can update roles
    if current_user.role not in [UserRole.ADMIN, UserRole.HR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin and HR can update roles"
        )
    
    user = user_service.get_user_by_id(db, data.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update role
    try:
        new_role = UserRole(data.role)
        user.role = new_role
        user.role_assigned = True  # Mark role as assigned
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role"
        )
    
    # Get or create employee record
    employee = db.query(Employee).filter(Employee.user_id == data.user_id).first()
    if not employee:
        # Create employee record if doesn't exist
        employee = Employee(
            user_id=data.user_id,
            employee_id=f"EMP{data.user_id:06d}"  # Generate employee ID
        )
        db.add(employee)
    
    # Update assigned managers
    if data.reporting_manager_id is not None:
        # Verify reporting manager exists
        manager = user_service.get_user_by_id(db, data.reporting_manager_id)
        if not manager:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reporting manager not found"
            )
        employee.reporting_manager_id = data.reporting_manager_id
    
    if data.department_head_id is not None:
        # Verify department head exists
        dept_head = user_service.get_user_by_id(db, data.department_head_id)
        if not dept_head:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department head not found"
            )
        employee.department_head_id = data.department_head_id
    
    if data.hr_id is not None:
        # Verify HR exists
        hr = user_service.get_user_by_id(db, data.hr_id)
        if not hr:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="HR not found"
            )
        if hr.role != UserRole.HR:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assigned user is not an HR"
            )
        employee.hr_id = data.hr_id
    
    db.commit()
    db.refresh(user)
    db.refresh(employee)
    
    return {
        "success": True,
        "message": "Role and assignments updated successfully",
        "data": {
            "user_id": user.id,
            "role": user.role.value,
            "employee": {
                "reporting_manager_id": employee.reporting_manager_id,
                "department_head_id": employee.department_head_id,
                "hr_id": employee.hr_id
            }
        }
    }
