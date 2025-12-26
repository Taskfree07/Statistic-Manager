"""
Authentication schemas.
"""

from datetime import datetime
from uuid import UUID

from pydantic import EmailStr, Field

from app.schemas.base import BaseSchema


class TokenPayload(BaseSchema):
    """JWT token payload."""
    
    sub: str = Field(description="Subject (user ID)")
    email: str = Field(description="User email")
    account_id: str = Field(description="Account ID")
    role: str = Field(description="User role")
    exp: int = Field(description="Expiration timestamp")
    iat: int = Field(description="Issued at timestamp")


class Token(BaseSchema):
    """Token response."""
    
    access_token: str = Field(description="JWT access token")
    refresh_token: str | None = Field(default=None, description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(description="Expiration time in seconds")


class UserProfile(BaseSchema):
    """User profile information."""
    
    id: UUID = Field(description="User ID")
    email: EmailStr = Field(description="Email address")
    display_name: str | None = Field(default=None, description="Display name")
    role: str = Field(description="User role")
    account_id: UUID = Field(description="Account ID")
    account_name: str = Field(description="Account name")
    last_login_at: datetime | None = Field(default=None, description="Last login timestamp")


class MicrosoftAuthCallback(BaseSchema):
    """Microsoft OAuth callback data."""
    
    code: str = Field(description="Authorization code")
    state: str | None = Field(default=None, description="State parameter")


class LoginRequest(BaseSchema):
    """Login request (for API key authentication)."""
    
    api_key: str = Field(description="API key for authentication")


class RefreshTokenRequest(BaseSchema):
    """Refresh token request."""
    
    refresh_token: str = Field(description="Refresh token")
