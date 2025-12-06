"""
Admin schemas for request/response models.
"""
from pydantic import BaseModel


class ConfigUpdateSchema(BaseModel):
    """Configuration update schema."""
    value: str

