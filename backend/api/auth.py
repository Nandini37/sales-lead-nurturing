"""
JWT Authentication API endpoints
"""
from ninja import Router
from pydantic import BaseModel, EmailStr
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from jose import jwt, JWTError
from django.conf import settings
from datetime import datetime, timedelta
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)

router = Router(tags=["authentication"])


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError:
        return None


@router.post("/login", response=TokenResponse)
def login(request, credentials: LoginRequest):
    """
    Authenticate user and return JWT token
    """
    try:
        user = authenticate(
            username=credentials.username,
            password=credentials.password
        )
        
        if user is None:
            from django.http import JsonResponse
            return JsonResponse(
                {"status": "error", "message": "Invalid credentials"},
                status=401
            )
        
        # Create token
        access_token_expires = timedelta(
            minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        )
        access_token = create_access_token(
            data={"sub": user.username, "user_id": user.id},
            expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
        
    except Exception as e:
        logger.error(f"Error in login: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500


class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str


@router.post("/register", response=Dict)
def register(request, data: RegisterRequest):
    """
    Register a new user (for demo purposes)
    """
    try:
        from django.http import JsonResponse
        
        if User.objects.filter(username=data.username).exists():
            return JsonResponse(
                {"status": "error", "message": "Username already exists"},
                status=400
            )
        
        if User.objects.filter(email=data.email).exists():
            return JsonResponse(
                {"status": "error", "message": "Email already exists"},
                status=400
            )
        
        user = User.objects.create_user(
            username=data.username,
            email=data.email,
            password=data.password
        )
        
        return {
            "status": "success",
            "message": "User created successfully",
            "user_id": user.id
        }
        
    except Exception as e:
        logger.error(f"Error in registration: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500


def get_user_from_token(request) -> Optional[User]:
    """Extract user from JWT token in request"""
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    
    if not auth_header.startswith('Bearer '):
        return None
    
    token = auth_header.split(' ')[1]
    payload = verify_token(token)
    
    if payload is None:
        return None
    
    username = payload.get('sub')
    if username:
        try:
            return User.objects.get(username=username)
        except User.DoesNotExist:
            return None
    
    return None

