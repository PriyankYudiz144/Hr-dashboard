"""
Meeting schemas for request/response models.
"""
from typing import Optional
from pydantic import BaseModel


class MeetingCreateSchema(BaseModel):
    """Meeting creation schema."""
    employee_id: str
    category: Optional[str] = None
    summary: str
    talking_points: Optional[str] = None
    decisions: Optional[str] = None
    follow_up_date: Optional[str] = None


class MeetingUpdateSchema(BaseModel):
    """Meeting update schema."""
    category: Optional[str] = None
    summary: Optional[str] = None
    talking_points: Optional[str] = None
    decisions: Optional[str] = None
    tags: Optional[str] = None
    status: Optional[str] = None
    severity: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    follow_up_date: Optional[str] = None


class MeetingCreateFullSchema(BaseModel):
    """Full meeting creation schema."""
    employee_id: str
    category: Optional[str] = None
    summary: str
    talking_points: Optional[str] = None
    decisions: Optional[str] = None
    follow_up_date: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    meeting_date: Optional[str] = None
    meeting_time: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = "scheduled"
    tags: Optional[str] = None
    severity: Optional[str] = None


class MeetingCategoryCreateSchema(BaseModel):
    """Meeting category creation schema."""
    name: str
    description: Optional[str] = None


class MeetingCategoryUpdateSchema(BaseModel):
    """Meeting category update schema."""
    name: Optional[str] = None
    description: Optional[str] = None


class ConfidentialNoteCreateSchema(BaseModel):
    """Confidential note creation schema."""
    employee_id: str
    note: str
    severity: Optional[str] = None


class ConfidentialNoteUpdateSchema(BaseModel):
    """Confidential note update schema."""
    note: Optional[str] = None
    severity: Optional[str] = None

