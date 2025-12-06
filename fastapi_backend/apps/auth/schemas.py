"""
Authentication schemas for request/response models.
"""
from pydantic import BaseModel, EmailStr
from apps.auth.models import UserRole


class UserRegister(BaseModel):
    """User registration schema."""
    email: EmailStr
    password: str
    full_name: str
    role: UserRole = UserRole.EMPLOYEE


class UserLogin(BaseModel):
    """User login schema."""
    email: EmailStr
    password: str
    role: str  # Added role field as per API schema


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class ResendOtpSchema(BaseModel):
    """Resend OTP schema."""
    email: EmailStr


class VerifySchema(BaseModel):
    """Email verification schema."""
    email: EmailStr
    otp: str
    type: str  # "email_verification" or "password_reset"


class RequestForgotPasswordSchema(BaseModel):
    """Request forgot password schema."""
    email: EmailStr


class ResetPasswordSchema(BaseModel):
    """Reset password schema."""
    hash_id: str  # OTP hash/ID
    new_password: str


class ChangePasswordSchema(BaseModel):
    """Change password schema."""
    old_password: str
    new_password: str


class UpdateUserSchema(BaseModel):
    """Update user schema."""
    full_name: str | None = None
    email: EmailStr | None = None
    role: str | None = None

