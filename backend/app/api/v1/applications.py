"""
Applications management API endpoints.
"""

import structlog
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.application import Application
from app.models.event_type import EventType
from app.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationUpdate,
    EventTypeCreate,
    EventTypeResponse,
    EventTypeUpdate,
)
from app.schemas.base import SuccessResponse

logger = structlog.get_logger()

router = APIRouter()


@router.get("/", response_model=list[ApplicationResponse])
async def list_applications(
    skip: int = 0,
    limit: int = 100,
    include_inactive: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """List all applications."""
    stmt = select(Application)
    
    if not include_inactive:
        stmt = stmt.where(Application.is_active == True)
    
    stmt = stmt.offset(skip).limit(limit).order_by(Application.app_name)
    
    result = await db.execute(stmt)
    apps = result.scalars().all()
    
    # Add event type count
    response = []
    for app in apps:
        count_stmt = select(func.count(EventType.id)).where(EventType.app_id == app.id)
        count_result = await db.execute(count_stmt)
        event_type_count = count_result.scalar() or 0
        
        app_dict = ApplicationResponse.model_validate(app).model_dump()
        app_dict["event_type_count"] = event_type_count
        response.append(ApplicationResponse(**app_dict))
    
    return response


@router.post("/", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
async def create_application(
    app_data: ApplicationCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create new application."""
    # Check if app_code already exists
    stmt = select(Application).where(Application.app_code == app_data.app_code)
    result = await db.execute(stmt)
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Application with code '{app_data.app_code}' already exists",
        )
    
    # Create application
    app = Application(**app_data.model_dump())
    db.add(app)
    await db.commit()
    await db.refresh(app)
    
    logger.info("application_created", app_code=app.app_code, app_id=str(app.id))
    
    return app


@router.get("/{app_code}", response_model=ApplicationResponse)
async def get_application(
    app_code: str,
    db: AsyncSession = Depends(get_db),
):
    """Get application by code."""
    stmt = select(Application).where(Application.app_code == app_code)
    result = await db.execute(stmt)
    app = result.scalar_one_or_none()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_code}' not found",
        )
    
    return app


@router.patch("/{app_code}", response_model=ApplicationResponse)
async def update_application(
    app_code: str,
    app_data: ApplicationUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update application."""
    stmt = select(Application).where(Application.app_code == app_code)
    result = await db.execute(stmt)
    app = result.scalar_one_or_none()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_code}' not found",
        )
    
    # Update fields
    update_data = app_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(app, field, value)
    
    await db.commit()
    await db.refresh(app)
    
    logger.info("application_updated", app_code=app.app_code)
    
    return app


@router.delete("/{app_code}", response_model=SuccessResponse)
async def delete_application(
    app_code: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete application (soft delete by setting is_active=False)."""
    stmt = select(Application).where(Application.app_code == app_code)
    result = await db.execute(stmt)
    app = result.scalar_one_or_none()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_code}' not found",
        )
    
    app.is_active = False
    await db.commit()
    
    logger.info("application_deleted", app_code=app.app_code)
    
    return SuccessResponse(message=f"Application '{app_code}' deleted successfully")


# Event Types endpoints

@router.get("/{app_code}/event-types", response_model=list[EventTypeResponse])
async def list_event_types(
    app_code: str,
    include_inactive: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """List event types for application."""
    # Get application
    app_stmt = select(Application).where(Application.app_code == app_code)
    app_result = await db.execute(app_stmt)
    app = app_result.scalar_one_or_none()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_code}' not found",
        )
    
    # Get event types
    stmt = select(EventType).where(EventType.app_id == app.id)
    
    if not include_inactive:
        stmt = stmt.where(EventType.is_active == True)
    
    stmt = stmt.order_by(EventType.event_name)
    
    result = await db.execute(stmt)
    event_types = result.scalars().all()
    
    # Add app info
    response = []
    for et in event_types:
        et_dict = EventTypeResponse.model_validate(et).model_dump()
        et_dict["app_code"] = app.app_code
        et_dict["app_name"] = app.app_name
        response.append(EventTypeResponse(**et_dict))
    
    return response


@router.post("/event-types", response_model=EventTypeResponse, status_code=status.HTTP_201_CREATED)
async def create_event_type(
    event_type_data: EventTypeCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create new event type."""
    # Get application
    app_stmt = select(Application).where(Application.app_code == event_type_data.app_code)
    app_result = await db.execute(app_stmt)
    app = app_result.scalar_one_or_none()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{event_type_data.app_code}' not found",
        )
    
    # Check if event_code already exists for this app
    stmt = select(EventType).where(
        EventType.app_id == app.id,
        EventType.event_code == event_type_data.event_code,
    )
    result = await db.execute(stmt)
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Event type '{event_type_data.event_code}' already exists for this application",
        )
    
    # Create event type
    data_dict = event_type_data.model_dump(exclude={"app_code"})
    event_type = EventType(app_id=app.id, **data_dict)
    
    db.add(event_type)
    await db.commit()
    await db.refresh(event_type)
    
    logger.info(
        "event_type_created",
        app_code=app.app_code,
        event_code=event_type.event_code,
    )
    
    return event_type


@router.patch("/event-types/{event_type_id}", response_model=EventTypeResponse)
async def update_event_type(
    event_type_id: str,
    event_type_data: EventTypeUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update event type."""
    from uuid import UUID
    
    stmt = select(EventType).where(EventType.id == UUID(event_type_id))
    result = await db.execute(stmt)
    event_type = result.scalar_one_or_none()
    
    if not event_type:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event type not found",
        )
    
    # Update fields
    update_data = event_type_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event_type, field, value)
    
    await db.commit()
    await db.refresh(event_type)
    
    logger.info("event_type_updated", event_type_id=event_type_id)
    
    return event_type
