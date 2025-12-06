"""
Feedback schemas for request/response models.
"""
from typing import Optional
from pydantic import BaseModel


class FeedbackCreateSchema(BaseModel):
    """Feedback creation schema."""
    employee_id: str
    feedback: str
    rating: Optional[int] = None


class FeedbackUpdateSchema(BaseModel):
    """Feedback update schema."""
    feedback: Optional[str] = None
    rating: Optional[int] = None

