"""
Decorators for common functionality.
"""
from functools import wraps
from typing import Callable, Any
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from apps.auth.models import User, UserRole


def require_role(*allowed_roles: UserRole):
    """
    Decorator to require specific user roles for an endpoint.
    
    Usage:
        @require_role(UserRole.ADMIN, UserRole.HR)
        async def some_endpoint(current_user: User = Depends(get_current_user)):
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            current_user = kwargs.get('current_user')
            if not current_user:
                # Try to get from args if it's a dependency
                for arg in args:
                    if isinstance(arg, User):
                        current_user = arg
                        break
            
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            if current_user.role not in allowed_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Access denied. Required roles: {[r.value for r in allowed_roles]}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def admin_only(func: Callable) -> Callable:
    """Decorator to require admin role."""
    return require_role(UserRole.ADMIN)(func)


def hr_only(func: Callable) -> Callable:
    """Decorator to require HR role."""
    return require_role(UserRole.HR)(func)


def manager_or_above(func: Callable) -> Callable:
    """Decorator to require manager role or above."""
    return require_role(UserRole.ADMIN, UserRole.HR, UserRole.MANAGER)(func)

