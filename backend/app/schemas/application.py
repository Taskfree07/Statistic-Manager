"""
Application schemas.
"""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import Field

from app.schemas.base import BaseSchema, IDSchema, TimestampSchema


class ApplicationBase(BaseSchema):
    """Base application schema."""
    
    app_code: str = Field(description="Unique application code", min_length=1, max_length=50)
    app_name: str = Field(description="Application name", min_length=1, max_length=100)
    description: str | None = Field(default=None, description="Application description")
    api_endpoint: str | None = Field(default=None, description="API endpoint URL")
    is_active: bool = Field(default=True, description="Active status")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class ApplicationCreate(ApplicationBase):
    """Schema for creating application."""
    pass


class ApplicationUpdate(BaseSchema):
    """Schema for updating application."""
    
    app_name: str | None = Field(default=None, description="Application name")
    description: str | None = Field(default=None, description="Application description")
    api_endpoint: str | None = Field(default=None, description="API endpoint URL")
    is_active: bool | None = Field(default=None, description="Active status")
    metadata: dict[str, Any] | None = Field(default=None, description="Additional metadata")


class ApplicationResponse(ApplicationBase, IDSchema, TimestampSchema):
    """Schema for application response."""
    
    event_type_count: int | None = Field(default=None, description="Number of event types")


class EventTypeBase(BaseSchema):
    """Base event type schema."""
    
    event_code: str = Field(description="Unique event code", min_length=1, max_length=100)
    event_name: str = Field(description="Event name", min_length=1, max_length=200)
    event_category: str | None = Field(default=None, description="Event category")
    description: str | None = Field(default=None, description="Event description")
    schema_definition: dict[str, Any] | None = Field(
        default=None,
        description="JSON schema for event data validation"
    )
    is_active: bool = Field(default=True, description="Active status")


class EventTypeCreate(EventTypeBase):
    """Schema for creating event type."""
    
    app_code: str = Field(description="Application code")


class EventTypeUpdate(BaseSchema):
    """Schema for updating event type."""
    
    event_name: str | None = Field(default=None, description="Event name")
    event_category: str | None = Field(default=None, description="Event category")
    description: str | None = Field(default=None, description="Event description")
    schema_definition: dict[str, Any] | None = Field(default=None, description="Schema definition")
    is_active: bool | None = Field(default=None, description="Active status")


class EventTypeResponse(EventTypeBase, IDSchema, TimestampSchema):
    """Schema for event type response."""
    
    app_id: UUID = Field(description="Application ID")
    app_code: str | None = Field(default=None, description="Application code")
    app_name: str | None = Field(default=None, description="Application name")
