"""
Authentication routes for login, registration, and token management.
"""
import random
import string
import hashlib
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
    security,
    get_current_user
)
from apps.auth.models import User, UserRole
from apps.auth.schemas import (
    UserRegister,
    UserLogin,
    TokenResponse,
    ResendOtpSchema,
    VerifySchema,
    RequestForgotPasswordSchema,
    ResetPasswordSchema,
    ChangePasswordSchema,
    UpdateUserSchema
)
from apps.services.email_service import email_service
from apps.services.redis_service import redis_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


def generate_otp(length: int = 6) -> str:
    """Generate a random OTP."""
    return ''.join(random.choices(string.digits, k=length))


@router.post("/register", response_model=dict)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Register a new user."""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        full_name=user_data.full_name,
        role=user_data.role
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Generate and send OTP for email verification
    otp = generate_otp()
    redis_service.set_otp(user_data.email, otp, expire_seconds=600)  # 10 minutes expiration
    
    # Send OTP email
    try:
        email_service.send_otp_email(user_data.email, otp)
    except Exception as e:
        # Log error but don't fail registration
        print(f"Error sending OTP email: {e}")
    
    return {
        "success": True,
        "message": "User registered successfully. Please check your email for OTP verification.",
        "data": {
            "id": new_user.id,
            "email": new_user.email,
            "full_name": new_user.full_name,
            "role": new_user.role.value
        }
    }


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login and get access token."""
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify role matches if provided
    if credentials.role and user.role.value != credentials.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Role mismatch"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    if user.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account has been deleted"
        )
    
    # Create tokens
    access_token = create_access_token(data={"email": user.email, "user_id": user.id})
    refresh_token = create_refresh_token(data={"email": user.email, "user_id": user.id})
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Refresh access token using refresh token."""
    token = credentials.credentials
    
    try:
        payload = decode_token(token)
        email = payload.get("email")
        
        if not email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        user = db.query(User).filter(User.email == email).first()
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Create new tokens
        access_token = create_access_token(data={"email": user.email, "user_id": user.id})
        refresh_token = create_refresh_token(data={"email": user.email, "user_id": user.id})
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )


@router.get("/me", response_model=dict)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current authenticated user information."""
    return {
        "success": True,
        "data": {
            "id": current_user.id,
            "email": current_user.email,
            "full_name": current_user.full_name,
            "role": current_user.role.value,
            "is_active": current_user.is_active,
            "is_verified": current_user.is_verified,
            "is_deleted": current_user.is_deleted,
            "role_assigned": current_user.role_assigned
        }
    }


@router.post("/resend-otp", response_model=dict)
async def resend_otp(data: ResendOtpSchema, db: Session = Depends(get_db)):
    """Resend OTP for email verification or password reset."""
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Generate new OTP
    otp = generate_otp()
    
    # Store OTP in Redis (10 minutes expiration)
    redis_service.set_otp(data.email, otp, expire_seconds=600)
    
    # Send OTP email
    email_service.send_otp_email(data.email, otp)
    
    return {
        "success": True,
        "message": "OTP sent successfully",
        "data": None
    }


@router.post("/verify-email", response_model=dict)
async def verify_email(data: VerifySchema, db: Session = Depends(get_db)):
    """Verify email with OTP."""
    print(f"[VERIFY-EMAIL] Request received: email={data.email}, otp={data.otp}, type={data.type}")
    
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        print(f"[VERIFY-EMAIL] User not found: {data.email}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get OTP from Redis
    stored_otp = redis_service.get_otp(data.email)
    print(f"[VERIFY-EMAIL] Stored OTP: {stored_otp}, Received OTP: {data.otp}, Match: {stored_otp == data.otp if stored_otp else False}")
    
    if not stored_otp:
        print(f"[VERIFY-EMAIL] No OTP found in Redis for {data.email}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP not found. Please request a new OTP."
        )
    
    if stored_otp != data.otp:
        print(f"[VERIFY-EMAIL] OTP mismatch: stored={stored_otp}, received={data.otp}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP. Please check and try again."
        )
    
    # Verify based on type
    print(data.type,"-------------------------------")
    if data.type == "email_verification" or data.type == "registration":
        # Mark email as verified
        user.is_verified = True
        db.commit()
        db.refresh(user)
        redis_service.delete_otp(data.email)
        return {
            "success": True,
            "message": "Email verified successfully",
            "data": None
        }
    
    elif data.type == "password_reset":
        # Generate a reset token and store email mapping
        reset_token = hashlib.sha256(f"{data.email}:{data.otp}".encode()).hexdigest()
        redis_service.set(f"reset_token:{reset_token}", data.email, expire=600)  # 10 minutes
        
        return {
            "success": True,
            "message": "OTP verified. Proceed to reset password.",
            "data": {"hash_id": reset_token}
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification type"
        )


@router.post("/logout", response_model=dict)
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: User = Depends(get_current_user)
):
    """Logout user (invalidate token)."""
    # In a production system, you might want to blacklist the token
    # For now, we'll just return success
    # You can implement token blacklisting using Redis
    
    token = credentials.credentials
    # Store blacklisted token in Redis (until it expires naturally)
    redis_service.set(f"blacklist:{token}", "true", expire=1800)  # 30 minutes
    
    return {
        "success": True,
        "message": "Logged out successfully",
        "data": None
    }


@router.post("/request-forgot-password", response_model=dict)
async def request_forgot_password(
    data: RequestForgotPasswordSchema,
    db: Session = Depends(get_db)
):
    """Request password reset OTP."""
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        # Don't reveal if user exists for security
        return {
            "success": True,
            "message": "If the email exists, an OTP has been sent",
            "data": None
        }
    
    # Generate OTP
    otp = generate_otp()
    
    # Store OTP in Redis
    redis_service.set_otp(data.email, otp, expire_seconds=600)
    
    # Send OTP email
    email_service.send_otp_email(data.email, otp)
    
    return {
        "success": True,
        "message": "If the email exists, an OTP has been sent",
        "data": None
    }


@router.post("/reset-password", response_model=dict)
async def reset_password(data: ResetPasswordSchema, db: Session = Depends(get_db)):
    """Reset password using OTP hash."""
    # In production, hash_id should be a JWT token or proper hash containing email
    # For this implementation, we'll use a simple approach where hash_id is stored in Redis
    # with email mapping during verify-email
    
    # Get email from hash_id stored in Redis
    email = redis_service.get(f"reset_token:{data.hash_id}")
    
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update password
    user.hashed_password = get_password_hash(data.new_password)
    db.commit()
    db.refresh(user)
    
    # Clean up tokens
    redis_service.delete(f"reset_token:{data.hash_id}")
    redis_service.delete_otp(email)
    
    return {
        "success": True,
        "message": "Password reset successfully",
        "data": None
    }


@router.post("/change-password", response_model=dict)
async def change_password(
    data: ChangePasswordSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change password for authenticated user."""
    # Verify old password
    if not verify_password(data.old_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect old password"
        )
    
    # Update password
    current_user.hashed_password = get_password_hash(data.new_password)
    db.commit()
    db.refresh(current_user)
    
    return {
        "success": True,
        "message": "Password changed successfully",
        "data": None
    }


@router.put("/update-user", response_model=dict)
async def update_user(
    data: UpdateUserSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user information."""
    # Check if email is being changed and if it's already taken
    if data.email and data.email != current_user.email:
        existing_user = db.query(User).filter(User.email == data.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        current_user.email = data.email
    
    if data.full_name:
        current_user.full_name = data.full_name
    
    if data.role:
        try:
            current_user.role = UserRole(data.role)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid role"
            )
    
    db.commit()
    db.refresh(current_user)
    
    return {
        "success": True,
        "message": "User updated successfully",
        "data": {
            "id": current_user.id,
            "email": current_user.email,
            "full_name": current_user.full_name,
            "role": current_user.role.value
        }
    }

