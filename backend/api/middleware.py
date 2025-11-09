"""
JWT Authentication middleware for Django Ninja
"""
from ninja.security import HttpBearer
from jose import jwt, JWTError
from django.conf import settings
from typing import Optional
from django.contrib.auth.models import User

logger = __import__('logging').getLogger(__name__)


class JWTAuth(HttpBearer):
    """JWT Authentication for Django Ninja"""
    
    def authenticate(self, request, token: str) -> Optional[User]:
        """Authenticate user from JWT token"""
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )
            username = payload.get('sub')
            if username:
                try:
                    return User.objects.get(username=username)
                except User.DoesNotExist:
                    return None
        except JWTError:
            return None
        except Exception as e:
            logger.error(f"Error in JWT authentication: {e}")
            return None
        
        return None

