"""
Attachment schemas for request/response models.
"""
from typing import Optional
from pydantic import BaseModel


class AttachmentUploadSchema(BaseModel):
    """Attachment upload schema (for form data validation)."""
    description: Optional[str] = None
    related_entity_type: Optional[str] = None
    related_entity_id: Optional[int] = None

