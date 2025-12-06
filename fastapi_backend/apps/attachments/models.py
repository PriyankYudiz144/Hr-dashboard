"""
Attachment models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from core.database import Base


class Attachment(Base):
    """Attachment model."""
    __tablename__ = "attachments"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=True)
    file_size = Column(Integer, nullable=True)  # size in bytes
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    related_entity_type = Column(String, nullable=True)  # e.g., "meeting", "employee", "feedback"
    related_entity_id = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Attachment(id={self.id}, filename={self.filename})>"

