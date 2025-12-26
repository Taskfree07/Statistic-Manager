"""
Analytics API endpoints - for querying metrics and statistics.
"""

from datetime import date, datetime, timedelta

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache import Cache, get_cache
from app.core.database import get_db
from app.models.account import Account
from app.models.application import Application
from app.models.event import Event
from app.models.event_type import EventType
from app.models.user import User
from app.schemas.metric import (
    AccountActivityStats,
    AppUsageStats,
    DashboardOverview,
    FeatureUsageStats,
    TimeSeriesDataPoint,
    TimeSeriesResponse,
    UserActivityStats,
)

logger = structlog.get_logger()

router = APIRouter()


@router.get("/dashboard", response_model=DashboardOverview)
async def get_dashboard_overview(
    db: AsyncSession = Depends(get_db),
    cache: Cache = Depends(get_cache),
):
    """
    Get dashboard overview with key metrics.
    """
    cache_key = "analytics:dashboard:overview"
    
    # Try cache first
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    now = datetime.utcnow()
    today = now.date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Total events
    stmt = select(func.count(Event.id)).where(Event.event_time >= today)
    result = await db.execute(stmt)
    total_events_today = result.scalar() or 0
    
    stmt = select(func.count(Event.id)).where(Event.event_time >= week_ago)
    result = await db.execute(stmt)
    total_events_week = result.scalar() or 0
    
    stmt = select(func.count(Event.id)).where(Event.event_time >= month_ago)
    result = await db.execute(stmt)
    total_events_month = result.scalar() or 0
    
    # Active users
    stmt = select(func.count(func.distinct(Event.user_id))).where(
        Event.event_time >= today
    )
    result = await db.execute(stmt)
    active_users_today = result.scalar() or 0
    
    stmt = select(func.count(func.distinct(Event.user_id))).where(
        Event.event_time >= week_ago
    )
    result = await db.execute(stmt)
    active_users_week = result.scalar() or 0
    
    stmt = select(func.count(func.distinct(Event.user_id))).where(
        Event.event_time >= month_ago
    )
    result = await db.execute(stmt)
    active_users_month = result.scalar() or 0
    
    # Accounts
    stmt = select(func.count(Account.id))
    result = await db.execute(stmt)
    total_accounts = result.scalar() or 0
    
    stmt = select(func.count(Account.id)).where(Account.is_active == True)
    result = await db.execute(stmt)
    active_accounts = result.scalar() or 0
    
    # Top apps
    stmt = (
        select(
            Application.app_code,
            Application.app_name,
            func.count(Event.id).label("total_events"),
            func.count(func.distinct(Event.user_id)).label("unique_users"),
            func.count(func.distinct(Event.account_id)).label("unique_accounts"),
            func.count(func.distinct(func.date(Event.event_time))).label("active_days"),
        )
        .join(Event, Event.app_id == Application.id)
        .where(Event.event_time >= week_ago)
        .group_by(Application.id, Application.app_code, Application.app_name)
        .order_by(func.count(Event.id).desc())
        .limit(5)
    )
    result = await db.execute(stmt)
    top_apps = [
        AppUsageStats(
            app_code=row.app_code,
            app_name=row.app_name,
            total_events=row.total_events,
            unique_users=row.unique_users,
            unique_accounts=row.unique_accounts,
            active_days=row.active_days,
        )
        for row in result
    ]
    
    # Recent activity (last 7 days)
    stmt = (
        select(
            func.date(Event.event_time).label("date"),
            func.count(Event.id).label("count"),
        )
        .where(Event.event_time >= week_ago)
        .group_by(func.date(Event.event_time))
        .order_by(func.date(Event.event_time))
    )
    result = await db.execute(stmt)
    recent_activity = [
        TimeSeriesDataPoint(timestamp=row.date, value=row.count)
        for row in result
    ]
    
    overview = DashboardOverview(
        total_events_today=total_events_today,
        total_events_this_week=total_events_week,
        total_events_this_month=total_events_month,
        active_users_today=active_users_today,
        active_users_this_week=active_users_week,
        active_users_this_month=active_users_month,
        total_accounts=total_accounts,
        active_accounts=active_accounts,
        top_apps=top_apps,
        recent_activity=recent_activity,
    )
    
    # Cache for 5 minutes
    await cache.set(cache_key, overview.dict(), ttl=300)
    
    return overview


@router.get("/apps/{app_code}/usage", response_model=AppUsageStats)
async def get_app_usage(
    app_code: str,
    start_date: date | None = None,
    end_date: date | None = None,
    db: AsyncSession = Depends(get_db),
    cache: Cache = Depends(get_cache),
):
    """
    Get usage statistics for specific application.
    """
    # Get application
    stmt = select(Application).where(Application.app_code == app_code)
    result = await db.execute(stmt)
    app = result.scalar_one_or_none()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_code}' not found",
        )
    
    # Default date range
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=30)
    
    cache_key = f"analytics:app:{app_code}:usage:{start_date}:{end_date}"
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Query stats
    stmt = select(
        func.count(Event.id).label("total_events"),
        func.count(func.distinct(Event.user_id)).label("unique_users"),
        func.count(func.distinct(Event.account_id)).label("unique_accounts"),
        func.count(func.distinct(func.date(Event.event_time))).label("active_days"),
    ).where(
        Event.app_id == app.id,
        Event.event_time >= start_date,
        Event.event_time < end_date + timedelta(days=1),
    )
    
    result = await db.execute(stmt)
    row = result.one()
    
    stats = AppUsageStats(
        app_code=app.app_code,
        app_name=app.app_name,
        total_events=row.total_events or 0,
        unique_users=row.unique_users or 0,
        unique_accounts=row.unique_accounts or 0,
        active_days=row.active_days or 0,
    )
    
    await cache.set(cache_key, stats.dict(), ttl=600)
    
    return stats


@router.get("/apps/{app_code}/features", response_model=list[FeatureUsageStats])
async def get_feature_usage(
    app_code: str,
    start_date: date | None = None,
    end_date: date | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    Get feature usage breakdown for application.
    """
    # Get application
    stmt = select(Application).where(Application.app_code == app_code)
    result = await db.execute(stmt)
    app = result.scalar_one_or_none()
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application '{app_code}' not found",
        )
    
    # Default date range
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=30)
    
    # Get total events for percentage calculation
    total_stmt = select(func.count(Event.id)).where(
        Event.app_id == app.id,
        Event.event_time >= start_date,
        Event.event_time < end_date + timedelta(days=1),
    )
    result = await db.execute(total_stmt)
    total_events = result.scalar() or 1  # Avoid division by zero
    
    # Query feature usage
    stmt = (
        select(
            EventType.event_name,
            func.count(Event.id).label("usage_count"),
            func.count(func.distinct(Event.user_id)).label("unique_users"),
        )
        .join(Event, Event.event_type_id == EventType.id)
        .where(
            Event.app_id == app.id,
            Event.event_time >= start_date,
            Event.event_time < end_date + timedelta(days=1),
        )
        .group_by(EventType.event_name)
        .order_by(func.count(Event.id).desc())
        .limit(limit)
    )
    
    result = await db.execute(stmt)
    
    return [
        FeatureUsageStats(
            feature_name=row.event_name,
            usage_count=row.usage_count,
            unique_users=row.unique_users,
            percentage=(row.usage_count / total_events) * 100,
        )
        for row in result
    ]


@router.get("/users/top", response_model=list[UserActivityStats])
async def get_top_users(
    app_code: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    days: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """
    Get top active users.
    """
    start_date = date.today() - timedelta(days=days)
    
    # Build query
    stmt = (
        select(
            User.id,
            User.email,
            User.display_name,
            func.count(Event.id).label("total_events"),
            func.count(func.distinct(func.date(Event.event_time))).label("active_days"),
            func.max(Event.event_time).label("last_activity"),
        )
        .join(Event, Event.user_id == User.id)
        .where(Event.event_time >= start_date)
    )
    
    # Filter by app if specified
    if app_code:
        stmt = stmt.join(Application, Application.id == Event.app_id).where(
            Application.app_code == app_code
        )
    
    stmt = (
        stmt.group_by(User.id, User.email, User.display_name)
        .order_by(func.count(Event.id).desc())
        .limit(limit)
    )
    
    result = await db.execute(stmt)
    
    # Get favorite apps for each user
    users_stats = []
    for row in result:
        # Query favorite apps
        app_stmt = (
            select(Application.app_code, func.count(Event.id).label("count"))
            .join(Event, Event.app_id == Application.id)
            .where(Event.user_id == row.id, Event.event_time >= start_date)
            .group_by(Application.app_code)
            .order_by(func.count(Event.id).desc())
            .limit(3)
        )
        app_result = await db.execute(app_stmt)
        favorite_apps = [app_row.app_code for app_row in app_result]
        
        users_stats.append(
            UserActivityStats(
                user_id=row.id,
                email=row.email,
                display_name=row.display_name,
                total_events=row.total_events,
                active_days=row.active_days,
                last_activity=row.last_activity,
                favorite_apps=favorite_apps,
            )
        )
    
    return users_stats


@router.get("/accounts/top", response_model=list[AccountActivityStats])
async def get_top_accounts(
    limit: int = Query(default=20, ge=1, le=100),
    days: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """
    Get top active accounts.
    """
    start_date = date.today() - timedelta(days=days)
    
    stmt = (
        select(
            Account.id,
            Account.account_name,
            Account.subscription_tier,
            func.count(Event.id).label("total_events"),
            func.count(func.distinct(Event.user_id)).label("active_users"),
            func.count(func.distinct(func.date(Event.event_time))).label("active_days"),
        )
        .join(Event, Event.account_id == Account.id)
        .where(Event.event_time >= start_date)
        .group_by(Account.id, Account.account_name, Account.subscription_tier)
        .order_by(func.count(Event.id).desc())
        .limit(limit)
    )
    
    result = await db.execute(stmt)
    
    return [
        AccountActivityStats(
            account_id=row.id,
            account_name=row.account_name,
            subscription_tier=row.subscription_tier,
            total_events=row.total_events,
            active_users=row.active_users,
            active_days=row.active_days,
        )
        for row in result
    ]
