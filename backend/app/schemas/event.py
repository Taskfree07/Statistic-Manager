"""
Event schemas for ingestion and retrieval.
"""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import Field, field_validator

from app.schemas.base import BaseSchema, IDSchema, TimestampSchema


class EventDataSchema(BaseSchema):
    """Flexible event data schema."""
    
    # This will accept any additional fields
    model_config = {"extra": "allow"}


class EventIngest(BaseSchema):
    """Schema for ingesting events from external apps."""
    
    event_code: str = Field(
        description="Event type code (e.g., 'resume_formatted')",
        min_length=1,
        max_length=100,
    )
    event_data: dict[str, Any] = Field(
        default_factory=dict,
        description="Event-specific data payload"
    )
    
    # User identification (required for user-specific events)
    microsoft_user_id: str | None = Field(
        default=None,
        description="Microsoft user ID"
    )
    email: str | None = Field(
        default=None,
        description="User email address"
    )
    
    # Optional context
    session_id: str | None = Field(
        default=None,
        max_length=100,
        description="Session identifier"
    )
    user_agent: str | None = Field(
        default=None,
        description="User agent string"
    )
    idempotency_key: str | None = Field(
        default=None,
        max_length=100,
        description="Idempotency key to prevent duplicates"
    )
    event_time: datetime | None = Field(
        default=None,
        description="Event timestamp (defaults to now)"
    )


class EventBatchIngest(BaseSchema):
    """Schema for batch event ingestion."""
    
    events: list[EventIngest] = Field(
        description="List of events to ingest",
        min_length=1,
        max_length=1000,
    )


class EventResponse(IDSchema, TimestampSchema):
    """Schema for event response."""
    
    event_time: datetime
    app_id: UUID
    event_type_id: UUID
    account_id: UUID
    user_id: UUID | None
    event_data: dict[str, Any]
    session_id: str | None
    source_system: str | None
    
    # Include related object names for easier consumption
    app_code: str | None = None
    event_code: str | None = None
    user_email: str | None = None


class EventQuery(BaseSchema):
    """Schema for querying events."""
    
    app_code: str | None = Field(default=None, description="Filter by app code")
    event_code: str | None = Field(default=None, description="Filter by event code")
    account_id: UUID | None = Field(default=None, description="Filter by account")
    user_id: UUID | None = Field(default=None, description="Filter by user")
    
    start_date: datetime | None = Field(default=None, description="Start date")
    end_date: datetime | None = Field(default=None, description="End date")
    
    session_id: str | None = Field(default=None, description="Filter by session")
    
    @field_validator("end_date")
    @classmethod
    def validate_date_range(cls, v, info):
        """Ensure end_date is after start_date."""
        if v and info.data.get("start_date") and v < info.data["start_date"]:
            raise ValueError("end_date must be after start_date")
        return v


class EventStats(BaseSchema):
    """Event statistics."""
    
    total_events: int = Field(description="Total number of events")
    unique_users: int = Field(description="Number of unique users")
    unique_sessions: int = Field(description="Number of unique sessions")
    date_range: tuple[datetime, datetime] | None = Field(
        default=None,
        description="Date range of events"
    )
