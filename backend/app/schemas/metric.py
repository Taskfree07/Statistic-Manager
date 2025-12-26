"""
Analytics and metrics schemas.
"""

from datetime import date, datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import Field, field_validator

from app.schemas.base import BaseSchema


class TimeSeriesDataPoint(BaseSchema):
    """Single data point in time series."""
    
    timestamp: datetime | date = Field(description="Time point")
    value: int | float = Field(description="Metric value")
    metadata: dict[str, Any] | None = Field(default=None, description="Additional metadata")


class TimeSeriesResponse(BaseSchema):
    """Time series data response."""
    
    metric_name: str = Field(description="Name of the metric")
    granularity: Literal["hour", "day", "week", "month"] = Field(description="Time granularity")
    data_points: list[TimeSeriesDataPoint] = Field(description="Time series data")
    total_value: int | float = Field(description="Sum of all values")
    average_value: float = Field(description="Average value")


class MetricQuery(BaseSchema):
    """Query parameters for metrics."""
    
    metric_name: str = Field(description="Metric to query")
    start_date: date | None = Field(default=None, description="Start date")
    end_date: date | None = Field(default=None, description="End date")
    granularity: Literal["hour", "day", "week", "month"] = Field(
        default="day",
        description="Time granularity"
    )
    
    # Filters
    app_code: str | None = Field(default=None, description="Filter by app")
    account_id: UUID | None = Field(default=None, description="Filter by account")
    user_id: UUID | None = Field(default=None, description="Filter by user")
    
    @field_validator("end_date")
    @classmethod
    def validate_date_range(cls, v, info):
        """Ensure end_date is after start_date."""
        if v and info.data.get("start_date") and v < info.data["start_date"]:
            raise ValueError("end_date must be after start_date")
        return v


class AppUsageStats(BaseSchema):
    """Application usage statistics."""
    
    app_code: str = Field(description="Application code")
    app_name: str = Field(description="Application name")
    total_events: int = Field(description="Total events")
    unique_users: int = Field(description="Unique users")
    unique_accounts: int = Field(description="Unique accounts")
    active_days: int = Field(description="Number of active days")
    growth_rate: float | None = Field(default=None, description="Growth rate percentage")


class UserActivityStats(BaseSchema):
    """User activity statistics."""
    
    user_id: UUID = Field(description="User ID")
    email: str = Field(description="User email")
    display_name: str | None = Field(default=None, description="Display name")
    total_events: int = Field(description="Total events")
    active_days: int = Field(description="Active days")
    last_activity: datetime = Field(description="Last activity timestamp")
    favorite_apps: list[str] = Field(description="Most used apps")


class AccountActivityStats(BaseSchema):
    """Account activity statistics."""
    
    account_id: UUID = Field(description="Account ID")
    account_name: str = Field(description="Account name")
    total_events: int = Field(description="Total events")
    active_users: int = Field(description="Active users")
    active_days: int = Field(description="Active days")
    subscription_tier: str | None = Field(default=None, description="Subscription tier")


class FeatureUsageStats(BaseSchema):
    """Feature usage statistics."""
    
    feature_name: str = Field(description="Feature/event name")
    usage_count: int = Field(description="Usage count")
    unique_users: int = Field(description="Unique users")
    percentage: float = Field(description="Percentage of total usage")


class DashboardOverview(BaseSchema):
    """Dashboard overview statistics."""
    
    total_events_today: int = Field(description="Total events today")
    total_events_this_week: int = Field(description="Total events this week")
    total_events_this_month: int = Field(description="Total events this month")
    
    active_users_today: int = Field(description="Active users today")
    active_users_this_week: int = Field(description="Active users this week")
    active_users_this_month: int = Field(description="Active users this month")
    
    total_accounts: int = Field(description="Total accounts")
    active_accounts: int = Field(description="Active accounts")
    
    top_apps: list[AppUsageStats] = Field(description="Top applications by usage")
    recent_activity: list[TimeSeriesDataPoint] = Field(description="Recent activity trend")


class ComparisonMetrics(BaseSchema):
    """Comparison metrics between time periods or entities."""
    
    current_period_value: int | float = Field(description="Current period value")
    previous_period_value: int | float = Field(description="Previous period value")
    change_absolute: int | float = Field(description="Absolute change")
    change_percentage: float = Field(description="Percentage change")
    trend: Literal["up", "down", "stable"] = Field(description="Trend direction")


class AnomalyDetection(BaseSchema):
    """Anomaly detection result."""
    
    timestamp: datetime = Field(description="Anomaly timestamp")
    metric_name: str = Field(description="Metric name")
    actual_value: float = Field(description="Actual value")
    expected_value: float = Field(description="Expected value")
    deviation: float = Field(description="Deviation from expected")
    severity: Literal["low", "medium", "high"] = Field(description="Severity level")
    description: str = Field(description="Anomaly description")
