"""
User models for Employee management.
"""
from sqlalchemy import Column, Integer, String, Date, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from core.database import Base


class Employee(Base):
    """Employee model."""
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    employee_id = Column(String, unique=True, index=True, nullable=False)
    department = Column(String, nullable=True)
    position = Column(String, nullable=True)
    hire_date = Column(Date, nullable=True)
    phone = Column(String, nullable=True)
    address = Column(Text, nullable=True)
    reporting_manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    department_head_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    hr_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    reporting_manager = relationship("User", foreign_keys=[reporting_manager_id], remote_side="User.id", viewonly=True)
    department_head = relationship("User", foreign_keys=[department_head_id], remote_side="User.id", viewonly=True)
    hr = relationship("User", foreign_keys=[hr_id], remote_side="User.id", viewonly=True)

    def __repr__(self):
        return f"<Employee(id={self.id}, employee_id={self.employee_id})>"

