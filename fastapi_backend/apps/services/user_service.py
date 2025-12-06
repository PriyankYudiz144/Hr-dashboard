"""
User service for user-related operations.
"""
from sqlalchemy.orm import Session
from typing import Optional, List
from fastapi import HTTPException, status

from apps.auth.models import User, UserRole
from apps.users.models import Employee


class UserService:
    """Service for user operations."""
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """
        Get user by email.
        
        Args:
            db: Database session
            email: User email
        
        Returns:
            User if found, None otherwise
        """
        return db.query(User).filter(
            User.email == email,
            User.is_deleted == False
        ).first()
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            db: Database session
            user_id: User ID
        
        Returns:
            User if found, None otherwise
        """
        return db.query(User).filter(
            User.id == user_id,
            User.is_deleted == False
        ).first()
    
    @staticmethod
    def get_all_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get all users with pagination.
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
        
        Returns:
            List of users
        """
        return db.query(User).filter(
            User.is_deleted == False
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_users_by_role(db: Session, role: UserRole, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get users by role.
        
        Args:
            db: Database session
            role: User role
            skip: Number of records to skip
            limit: Maximum number of records to return
        
        Returns:
            List of users with the specified role
        """
        return db.query(User).filter(User.role == role).offset(skip).limit(limit).all()
    
    @staticmethod
    def create_user(
        db: Session,
        email: str,
        hashed_password: str,
        full_name: str,
        role: UserRole = UserRole.EMPLOYEE
    ) -> User:
        """
        Create a new user.
        
        Args:
            db: Database session
            email: User email
            hashed_password: Hashed password
            full_name: User full name
            role: User role
        
        Returns:
            Created user
        
        Raises:
            HTTPException: If user with email already exists
        """
        existing_user = UserService.get_user_by_email(db, email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )
        
        new_user = User(
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            role=role
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return new_user
    
    @staticmethod
    def update_user_role(db: Session, user_id: int, new_role: UserRole) -> User:
        """
        Update user role.
        
        Args:
            db: Database session
            user_id: User ID
            new_role: New role
        
        Returns:
            Updated user
        
        Raises:
            HTTPException: If user not found
        """
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        user.role = new_role
        db.commit()
        db.refresh(user)
        
        return user
    
    @staticmethod
    def deactivate_user(db: Session, user_id: int) -> User:
        """
        Deactivate a user.
        
        Args:
            db: Database session
            user_id: User ID
        
        Returns:
            Updated user
        
        Raises:
            HTTPException: If user not found
        """
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        user.is_active = False
        db.commit()
        db.refresh(user)
        
        return user
    
    @staticmethod
    def activate_user(db: Session, user_id: int) -> User:
        """
        Activate a user.
        
        Args:
            db: Database session
            user_id: User ID
        
        Returns:
            Updated user
        
        Raises:
            HTTPException: If user not found
        """
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        user.is_active = True
        db.commit()
        db.refresh(user)
        
        return user
    
    @staticmethod
    def get_employee_by_user_id(db: Session, user_id: int) -> Optional[Employee]:
        """
        Get employee by user ID.
        
        Args:
            db: Database session
            user_id: User ID
        
        Returns:
            Employee if found, None otherwise
        """
        return db.query(Employee).filter(Employee.user_id == user_id).first()
    
    @staticmethod
    def get_employee_by_employee_id(db: Session, employee_id: str) -> Optional[Employee]:
        """
        Get employee by employee ID.
        
        Args:
            db: Database session
            employee_id: Employee ID
        
        Returns:
            Employee if found, None otherwise
        """
        return db.query(Employee).filter(Employee.employee_id == employee_id).first()


# Create a singleton instance
user_service = UserService()

