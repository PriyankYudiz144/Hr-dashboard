"""
User schemas for request/response models.
"""
from typing import Optional
from pydantic import BaseModel


class UpdateRoleAssignedSchema(BaseModel):
    """Update role assigned schema."""
    user_id: int
    role: str
    reporting_manager_id: Optional[int] = None
    department_head_id: Optional[int] = None
    hr_id: Optional[int] = None


class EmployeeCreateSchema(BaseModel):
    """Employee creation schema."""
    user_id: int
    employee_id: str
    department: Optional[str] = None
    position: Optional[str] = None
    hire_date: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    reporting_manager_id: Optional[int] = None
    department_head_id: Optional[int] = None
    hr_id: Optional[int] = None


class EmployeeUpdateSchema(BaseModel):
    """Employee update schema."""
    employee_id: Optional[str] = None
    department: Optional[str] = None
    position: Optional[str] = None
    hire_date: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    reporting_manager_id: Optional[int] = None
    department_head_id: Optional[int] = None
    hr_id: Optional[int] = None

