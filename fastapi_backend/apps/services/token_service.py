"""
Token service for JWT token management.
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from jose import jwt, JWTError
from core.config import settings


class TokenService:
    """Service for JWT token operations."""
    
    @staticmethod
    def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """
        Create a JWT access token.
        
        Args:
            data: Data to encode in token
            expires_delta: Optional expiration time delta
        
        Returns:
            Encoded JWT token
        """
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """
        Create a JWT refresh token.
        
        Args:
            data: Data to encode in token
            expires_delta: Optional expiration time delta
        
        Returns:
            Encoded JWT refresh token
        """
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, settings.JWT_REFRESH_SECRET, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def decode_token(token: str, token_type: str = "access") -> Dict[str, Any]:
        """
        Decode a JWT token.
        
        Args:
            token: JWT token to decode
            token_type: Type of token ("access" or "refresh")
        
        Returns:
            Decoded token payload
        
        Raises:
            JWTError: If token is invalid or expired
        """
        secret = settings.JWT_SECRET if token_type == "access" else settings.JWT_REFRESH_SECRET
        return jwt.decode(token, secret, algorithms=[settings.ALGORITHM])
    
    @staticmethod
    def verify_token(token: str, token_type: str = "access") -> bool:
        """
        Verify if a token is valid.
        
        Args:
            token: JWT token to verify
            token_type: Type of token ("access" or "refresh")
        
        Returns:
            True if token is valid, False otherwise
        """
        try:
            TokenService.decode_token(token, token_type)
            return True
        except JWTError:
            return False
    
    @staticmethod
    def get_token_payload(token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
        """
        Get token payload without raising exception.
        
        Args:
            token: JWT token
            token_type: Type of token ("access" or "refresh")
        
        Returns:
            Token payload if valid, None otherwise
        """
        try:
            return TokenService.decode_token(token, token_type)
        except JWTError:
            return None


# Create a singleton instance
token_service = TokenService()

