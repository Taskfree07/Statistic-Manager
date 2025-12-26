"""V1 API Router configuration."""

from fastapi import APIRouter

from app.api.v1 import analytics, applications, auth, events

api_router = APIRouter()

# Health check
@api_router.get("/health")
async def health():
    """API health check."""
    return {"status": "healthy", "version": "v1"}

# Include routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(events.router, prefix="/events", tags=["Events"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(applications.router, prefix="/applications", tags=["Applications"])
