"""
Authentication and authorization service.
"""

import secrets
from datetime import datetime, timedelta
from typing import Any

import bcrypt
import structlog
from fastapi import HTTPException, status
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.api_key import APIKey
from app.models.application import Application
from app.models.user import User

logger = structlog.get_logger()


def hash_password(password: str) -> str:
    """Hash password using bcrypt."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash."""
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """
    Create JWT access token.
    
    Args:
        data: Token payload data
        expires_delta: Token expiration time
        
    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.jwt_access_token_expire_minutes
        )
    
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    
    encoded_jwt = jwt.encode(
        to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )
    
    return encoded_jwt


def decode_token(token: str) -> dict[str, Any]:
    """
    Decode and validate JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        Token payload
        
    Raises:
        HTTPException: If token is invalid
    """
    try:
        payload = jwt.decode(
            token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        )
        return payload
    except JWTError as e:
        logger.error("token_decode_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def generate_api_key() -> tuple[str, str, str]:
    """
    Generate API key for application.
    
    Returns:
        Tuple of (api_key, key_hash, key_prefix)
    """
    # Generate random key (32 bytes = 64 hex chars)
    api_key = secrets.token_urlsafe(32)
    
    # Get prefix (first 8 chars for identification)
    key_prefix = api_key[:8]
    
    # Hash the key for storage
    key_hash = hash_password(api_key)
    
    return api_key, key_hash, key_prefix


async def verify_api_key(api_key: str, db: AsyncSession) -> Application:
    """
    Verify API key and return associated application.
    
    Args:
        api_key: API key string
        db: Database session
        
    Returns:
        Application associated with the API key
        
    Raises:
        HTTPException: If API key is invalid or expired
    """
    # Get key prefix
    key_prefix = api_key[:8]
    
    # Find API key by prefix
    stmt = select(APIKey).where(
        APIKey.key_prefix == key_prefix,
        APIKey.is_active == True,
    )
    result = await db.execute(stmt)
    db_key = result.scalar_one_or_none()
    
    if not db_key:
        logger.warning("invalid_api_key", key_prefix=key_prefix)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
    
    # Verify key hash
    if not verify_password(api_key, db_key.key_hash):
        logger.warning("api_key_hash_mismatch", key_prefix=key_prefix)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
    
    # Check expiration
    if db_key.expires_at and db_key.expires_at < datetime.utcnow():
        logger.warning("api_key_expired", key_prefix=key_prefix)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key expired",
        )
    
    # Update last used timestamp
    db_key.last_used_at = datetime.utcnow()
    await db.commit()
    
    # Get and return application
    stmt = select(Application).where(Application.id == db_key.app_id)
    result = await db.execute(stmt)
    app = result.scalar_one()
    
    logger.info("api_key_verified", app_code=app.app_code, key_prefix=key_prefix)
    
    return app


async def get_current_user(token: str, db: AsyncSession) -> User:
    """
    Get current user from JWT token.
    
    Args:
        token: JWT access token
        db: Database session
        
    Returns:
        Current user
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    payload = decode_token(token)
    
    user_id: str = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    
    from uuid import UUID
    
    stmt = select(User).where(User.id == UUID(user_id))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is inactive",
        )
    
    return user


def check_permission(user: User, required_role: str) -> bool:
    """
    Check if user has required role/permission.
    
    Args:
        user: User object
        required_role: Required role (admin, manager, user, viewer)
        
    Returns:
        True if user has permission
    """
    role_hierarchy = {
        "admin": 4,
        "manager": 3,
        "user": 2,
        "viewer": 1,
    }
    
    user_level = role_hierarchy.get(user.role, 0)
    required_level = role_hierarchy.get(required_role, 0)
    
    return user_level >= required_level
