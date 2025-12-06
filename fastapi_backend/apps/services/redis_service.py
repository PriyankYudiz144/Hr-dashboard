"""
Redis service for caching and session management.
"""
import redis
import json
from typing import Optional, Any
from datetime import timedelta

from core.config import settings


class RedisService:
    """Service for Redis operations."""
    
    def __init__(self):
        """Initialize Redis connection."""
        try:
            self.redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                decode_responses=True
            )
            # Test connection
            self.redis_client.ping()
        except Exception as e:
            print(f"Redis connection error: {e}")
            self.redis_client = None
    
    def set(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        """
        Set a value in Redis.
        
        Args:
            key: Redis key
            value: Value to store (will be JSON serialized)
            expire: Expiration time in seconds
        
        Returns:
            True if successful, False otherwise
        """
        if not self.redis_client:
            return False
        
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            
            if expire:
                return self.redis_client.setex(key, expire, value)
            else:
                return self.redis_client.set(key, value)
        except Exception as e:
            print(f"Redis set error: {e}")
            return False
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get a value from Redis.
        
        Args:
            key: Redis key
        
        Returns:
            Value if found, None otherwise
        """
        if not self.redis_client:
            return None
        
        try:
            value = self.redis_client.get(key)
            if value is None:
                return None
            
            # Try to parse as JSON, if fails return as string
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        except Exception as e:
            print(f"Redis get error: {e}")
            return None
    
    def delete(self, key: str) -> bool:
        """
        Delete a key from Redis.
        
        Args:
            key: Redis key
        
        Returns:
            True if successful, False otherwise
        """
        if not self.redis_client:
            return False
        
        try:
            return bool(self.redis_client.delete(key))
        except Exception as e:
            print(f"Redis delete error: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """
        Check if a key exists in Redis.
        
        Args:
            key: Redis key
        
        Returns:
            True if key exists, False otherwise
        """
        if not self.redis_client:
            return False
        
        try:
            return bool(self.redis_client.exists(key))
        except Exception as e:
            print(f"Redis exists error: {e}")
            return False
    
    def set_otp(self, email: str, otp: str, expire_seconds: int = 600) -> bool:
        """
        Store OTP in Redis with expiration.
        
        Args:
            email: User email
            otp: OTP code
            expire_seconds: Expiration time in seconds (default 10 minutes)
        
        Returns:
            True if successful, False otherwise
        """
        key = f"otp:{email}"
        return self.set(key, otp, expire=expire_seconds)
    
    def get_otp(self, email: str) -> Optional[str]:
        """
        Get OTP from Redis.
        
        Args:
            email: User email
        
        Returns:
            OTP if found, None otherwise
        """
        key = f"otp:{email}"
        return self.get(key)
    
    def delete_otp(self, email: str) -> bool:
        """
        Delete OTP from Redis.
        
        Args:
            email: User email
        
        Returns:
            True if successful, False otherwise
        """
        key = f"otp:{email}"
        return self.delete(key)


# Create a singleton instance
redis_service = RedisService()

