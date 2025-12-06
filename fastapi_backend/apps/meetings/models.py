"""
Meeting models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Date, Time
from sqlalchemy.orm import relationship

from core.database import Base


class MeetingCategory(Base):
    """Meeting category model."""
    __tablename__ = "meeting_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    meetings = relationship("Meeting", back_populates="category")

    def __repr__(self):
        return f"<MeetingCategory(id={self.id}, name={self.name})>"


class Meeting(Base):
    """Meeting model."""
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    talking_points = Column(Text, nullable=True)
    decisions = Column(Text, nullable=True)
    tags = Column(String, nullable=True)
    severity = Column(String, nullable=True)  # low, medium, high, critical
    category_id = Column(Integer, ForeignKey("meeting_categories.id"), nullable=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    meeting_date = Column(Date, nullable=False)
    meeting_time = Column(Time, nullable=True)
    follow_up_date = Column(Date, nullable=True)
    location = Column(String, nullable=True)
    status = Column(String, default="scheduled", nullable=False)  # scheduled, completed, cancelled
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    category = relationship("MeetingCategory", back_populates="meetings")
    hr_notes = relationship("HRConfidentialNote", back_populates="meeting", foreign_keys="HRConfidentialNote.meeting_id", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Meeting(id={self.id}, title={self.title})>"


class HRConfidentialNote(Base):
    """HR confidential notes for meetings."""
    __tablename__ = "hr_confidential_notes"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    note = Column(Text, nullable=False)
    severity = Column(String, nullable=True)  # low, medium, high, critical
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    meeting = relationship("Meeting", back_populates="hr_notes")

    def __repr__(self):
        return f"<HRConfidentialNote(id={self.id}, meeting_id={self.meeting_id})>"

