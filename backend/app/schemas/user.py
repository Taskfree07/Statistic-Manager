"""
User and account schemas.
"""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import EmailStr, Field

from app.schemas.base import BaseSchema, IDSchema, TimestampSchema


class AccountBase(BaseSchema):
    """Base account schema."""
    
    account_code: str = Field(description="Unique account code", min_length=1, max_length=100)
    account_name: str = Field(description="Account name", min_length=1, max_length=200)
    account_type: str | None = Field(default=None, description="Account type")
    subscription_tier: str | None = Field(default=None, description="Subscription tier")
    microsoft_tenant_id: str | None = Field(default=None, description="Microsoft tenant ID")
    is_active: bool = Field(default=True, description="Active status")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class AccountCreate(AccountBase):
    """Schema for creating account."""
    pass


class AccountUpdate(BaseSchema):
    """Schema for updating account."""
    
    account_name: str | None = Field(default=None, description="Account name")
    account_type: str | None = Field(default=None, description="Account type")
    subscription_tier: str | None = Field(default=None, description="Subscription tier")
    is_active: bool | None = Field(default=None, description="Active status")
    metadata: dict[str, Any] | None = Field(default=None, description="Additional metadata")


class AccountResponse(AccountBase, IDSchema, TimestampSchema):
    """Schema for account response."""
    
    user_count: int | None = Field(default=None, description="Number of users")


class UserBase(BaseSchema):
    """Base user schema."""
    
    microsoft_user_id: str = Field(description="Microsoft user ID", min_length=1, max_length=100)
    email: EmailStr = Field(description="Email address")
    display_name: str | None = Field(default=None, description="Display name")
    role: str = Field(default="user", description="User role")
    is_active: bool = Field(default=True, description="Active status")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class UserCreate(UserBase):
    """Schema for creating user."""
    
    account_code: str = Field(description="Account code")


class UserUpdate(BaseSchema):
    """Schema for updating user."""
    
    display_name: str | None = Field(default=None, description="Display name")
    role: str | None = Field(default=None, description="User role")
    is_active: bool | None = Field(default=None, description="Active status")
    metadata: dict[str, Any] | None = Field(default=None, description="Additional metadata")


class UserResponse(UserBase, IDSchema, TimestampSchema):
    """Schema for user response."""
    
    account_id: UUID = Field(description="Account ID")
    account_name: str | None = Field(default=None, description="Account name")
    last_login_at: datetime | None = Field(default=None, description="Last login timestamp")
