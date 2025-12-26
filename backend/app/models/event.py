"""
Event model - stores all tracked events from applications.
This will be converted to a TimescaleDB hypertable for time-series optimization.
"""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import INET, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.account import Account
    from app.models.application import Application
    from app.models.event_type import EventType
    from app.models.user import User


class Event(Base):
    """Event model for tracking user actions and metrics."""

    __tablename__ = "events"
    __table_args__ = (
        Index("idx_events_app_time", "app_id", "event_time"),
        Index("idx_events_account_time", "account_id", "event_time"),
        Index("idx_events_user_time", "user_id", "event_time"),
        Index("idx_events_type_time", "event_type_id", "event_time"),
        Index("idx_events_session", "session_id"),
        Index("idx_events_idempotency", "idempotency_key", unique=True),
        Index("idx_events_data_gin", "event_data", postgresql_using="gin"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), default=uuid.uuid4)
    event_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False, primary_key=True
    )
    
    # Foreign keys
    app_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("applications.id"), nullable=False
    )
    event_type_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("event_types.id"), nullable=False
    )
    account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False
    )
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    
    # Event payload
    event_data: Mapped[dict] = mapped_column(JSONB, default=dict)
    
    # Contextual information
    session_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    ip_address: Mapped[str | None] = mapped_column(INET, nullable=True)
    user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Metadata
    idempotency_key: Mapped[str | None] = mapped_column(String(100), nullable=True)
    source_system: Mapped[str | None] = mapped_column(String(50), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )

    # Relationships
    application: Mapped["Application"] = relationship("Application", back_populates="events")
    event_type: Mapped["EventType"] = relationship("EventType", back_populates="events")
    account: Mapped["Account"] = relationship("Account", back_populates="events")
    user: Mapped["User"] = relationship("User", back_populates="events")

    def __repr__(self) -> str:
        return f"<Event(id='{self.id}', event_time='{self.event_time}')>"
