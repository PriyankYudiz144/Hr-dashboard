"""
Main FastAPI application entry point.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Import all models first to ensure they're registered
from apps.auth.models import User, UserRole
from apps.users.models import Employee
from apps.meetings.models import Meeting, MeetingCategory, HRConfidentialNote
from apps.feedback.models import ManagerFeedback
from apps.attachments.models import Attachment

from apps.auth.router import router as auth_router
from apps.users.router import router as users_router
from apps.meetings.router import router as meetings_router
from apps.feedback.router import router as feedback_router
from apps.attachments.router import router as attachments_router
from apps.admin.router import router as admin_router

# Rate limiter setup
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="HR Dashboard API",
    description="FastAPI backend for HR Dashboard application",
    version="1.0.0"
)

# Custom rate limit handler
def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={
            "success": False,
            "message": "Too many requests. Please try again later.",
            "data": None
        }
    )

# Rate limiter state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, custom_rate_limit_handler)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(meetings_router)
app.include_router(feedback_router)
app.include_router(attachments_router)
app.include_router(admin_router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to HR Dashboard API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
