"""
Events API endpoints - for ingesting and querying events.
"""

import uuid
from datetime import datetime

import structlog
from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache import Cache, get_cache
from app.core.database import get_db
from app.models.account import Account
from app.models.application import Application
from app.models.event import Event
from app.models.event_type import EventType
from app.models.user import User
from app.schemas.base import SuccessResponse
from app.schemas.event import (
    EventBatchIngest,
    EventIngest,
    EventQuery,
    EventResponse,
)
from app.services.auth_service import verify_api_key

logger = structlog.get_logger()

router = APIRouter()


async def get_or_create_user(
    db: AsyncSession,
    account_id: uuid.UUID,
    microsoft_user_id: str | None,
    email: str | None,
) -> uuid.UUID | None:
    """Get or create user."""
    if not microsoft_user_id and not email:
        return None
    
    from sqlalchemy import select
    
    # Try to find existing user
    if microsoft_user_id:
        stmt = select(User).where(User.microsoft_user_id == microsoft_user_id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if user:
            return user.id
    
    # Create new user if needed
    if email:
        user = User(
            account_id=account_id,
            microsoft_user_id=microsoft_user_id or f"unknown_{uuid.uuid4()}",
            email=email,
        )
        db.add(user)
        await db.flush()
        return user.id
    
    return None


@router.post("/ingest", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def ingest_event(
    event: EventIngest,
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
    cache: Cache = Depends(get_cache),
):
    """
    Ingest a single event from external application.
    
    Requires API key authentication via X-API-Key header.
    """
    from sqlalchemy import select
    
    # Verify API key and get application
    app = await verify_api_key(x_api_key, db)
    
    # Get event type
    stmt = select(EventType).where(
        EventType.app_id == app.id,
        EventType.event_code == event.event_code,
        EventType.is_active == True,
    )
    result = await db.execute(stmt)
    event_type = result.scalar_one_or_none()
    
    if not event_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Event type '{event.event_code}' not found for application '{app.app_code}'",
        )
    
    # Get account (for now, use a default account or extract from API key metadata)
    # In production, this should be properly mapped
    stmt = select(Account).limit(1)
    result = await db.execute(stmt)
    account = result.scalar_one_or_none()
    
    if not account:
        # Create default account if none exists
        account = Account(
            account_code="default",
            account_name="Default Account",
        )
        db.add(account)
        await db.flush()
    
    # Get or create user
    user_id = await get_or_create_user(
        db, account.id, event.microsoft_user_id, event.email
    )
    
    # Check for duplicate using idempotency key
    if event.idempotency_key:
        stmt = select(Event).where(Event.idempotency_key == event.idempotency_key)
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()
        
        if existing:
            logger.info(
                "duplicate_event_ignored",
                idempotency_key=event.idempotency_key,
                event_id=str(existing.id),
            )
            return SuccessResponse(
                message="Event already processed (duplicate)",
                data={"event_id": str(existing.id)},
            )
    
    # Create event
    db_event = Event(
        event_time=event.event_time or datetime.utcnow(),
        app_id=app.id,
        event_type_id=event_type.id,
        account_id=account.id,
        user_id=user_id,
        event_data=event.event_data,
        session_id=event.session_id,
        user_agent=event.user_agent,
        idempotency_key=event.idempotency_key,
        source_system=app.app_code,
    )
    
    db.add(db_event)
    await db.commit()
    
    # Invalidate relevant caches
    await cache.delete_pattern(f"analytics:app:{app.app_code}:*")
    await cache.delete_pattern(f"analytics:account:{account.id}:*")
    
    logger.info(
        "event_ingested",
        event_id=str(db_event.id),
        app_code=app.app_code,
        event_code=event.event_code,
        account_id=str(account.id),
    )
    
    return SuccessResponse(
        message="Event ingested successfully",
        data={"event_id": str(db_event.id)},
    )


@router.post("/ingest/batch", response_model=SuccessResponse)
async def ingest_events_batch(
    batch: EventBatchIngest,
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: AsyncSession = Depends(get_db),
    cache: Cache = Depends(get_cache),
):
    """
    Ingest multiple events in batch.
    
    More efficient for bulk ingestion.
    """
    from sqlalchemy import select
    
    # Verify API key
    app = await verify_api_key(x_api_key, db)
    
    ingested_count = 0
    skipped_count = 0
    event_ids = []
    
    for event in batch.events:
        try:
            # Get event type
            stmt = select(EventType).where(
                EventType.app_id == app.id,
                EventType.event_code == event.event_code,
                EventType.is_active == True,
            )
            result = await db.execute(stmt)
            event_type = result.scalar_one_or_none()
            
            if not event_type:
                logger.warning(
                    "event_type_not_found",
                    event_code=event.event_code,
                    app_code=app.app_code,
                )
                skipped_count += 1
                continue
            
            # Get account
            stmt = select(Account).limit(1)
            result = await db.execute(stmt)
            account = result.scalar_one()
            
            # Get or create user
            user_id = await get_or_create_user(
                db, account.id, event.microsoft_user_id, event.email
            )
            
            # Check for duplicate
            if event.idempotency_key:
                stmt = select(Event).where(Event.idempotency_key == event.idempotency_key)
                result = await db.execute(stmt)
                if result.scalar_one_or_none():
                    skipped_count += 1
                    continue
            
            # Create event
            db_event = Event(
                event_time=event.event_time or datetime.utcnow(),
                app_id=app.id,
                event_type_id=event_type.id,
                account_id=account.id,
                user_id=user_id,
                event_data=event.event_data,
                session_id=event.session_id,
                user_agent=event.user_agent,
                idempotency_key=event.idempotency_key,
                source_system=app.app_code,
            )
            
            db.add(db_event)
            event_ids.append(str(db_event.id))
            ingested_count += 1
            
        except Exception as e:
            logger.error("batch_event_failed", error=str(e), event=event.dict())
            skipped_count += 1
    
    await db.commit()
    
    # Invalidate caches
    await cache.delete_pattern(f"analytics:app:{app.app_code}:*")
    
    logger.info(
        "batch_ingestion_completed",
        app_code=app.app_code,
        ingested=ingested_count,
        skipped=skipped_count,
    )
    
    return SuccessResponse(
        message=f"Batch ingestion completed: {ingested_count} ingested, {skipped_count} skipped",
        data={
            "ingested": ingested_count,
            "skipped": skipped_count,
            "event_ids": event_ids,
        },
    )
