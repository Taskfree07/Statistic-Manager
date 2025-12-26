# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Clone & Setup Environment

```bash
# Clone repository
cd "Statistics Analysis"

# Backend setup
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Copy environment file
copy .env.example .env
```

### Step 2: Start Database Services

```bash
# Using Docker (easiest)
docker run -d --name analytics-postgres \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=analytics_hub \
  -p 5432:5432 \
  timescale/timescaledb:latest-pg15

docker run -d --name analytics-redis \
  -p 6379:6379 \
  redis:7-alpine
```

### Step 3: Initialize Database

```bash
# Run migrations
cd backend
alembic upgrade head

# Seed sample data
python scripts/seed_data.py
```

### Step 4: Start Backend

```bash
cd backend
uvicorn app.main:app --reload
```

Backend running at: http://localhost:8000

- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### Step 5: Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend running at: http://localhost:3000

## 🧪 Test the System

### 1. Generate an API Key

```python
# backend/scripts/generate_api_key.py
import asyncio
from app.core.database import AsyncSessionLocal
from app.models.application import Application
from app.models.api_key import APIKey
from app.services.auth_service import generate_api_key

async def create_api_key():
    async with AsyncSessionLocal() as db:
        # Get first application
        from sqlalchemy import select
        stmt = select(Application).where(Application.app_code == "resume_formatter")
        result = await db.execute(stmt)
        app = result.scalar_one()
        
        # Generate API key
        api_key, key_hash, key_prefix = generate_api_key()
        
        # Save to database
        db_key = APIKey(
            app_id=app.id,
            key_name="Test Key",
            key_hash=key_hash,
            key_prefix=key_prefix,
            permissions=["write:events"]
        )
        
        db.add(db_key)
        await db.commit()
        
        print(f"API Key: {api_key}")
        print(f"Keep this key safe!")

if __name__ == "__main__":
    asyncio.run(create_api_key())
```

Run: `python scripts/generate_api_key.py`

### 2. Send a Test Event

```python
import httpx

API_KEY = "your-api-key-here"  # From previous step
API_URL = "http://localhost:8000/api/v1"

headers = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

# Send test event
response = httpx.post(
    f"{API_URL}/events/ingest",
    headers=headers,
    json={
        "event_code": "resume_formatted",
        "event_data": {
            "format_type": "professional",
            "success": True,
            "processing_time_ms": 1250
        },
        "email": "test@example.com"
    }
)

print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
```

### 3. View in Dashboard

1. Open http://localhost:3000
2. Navigate to Dashboard
3. See your event in the analytics!

## 📊 What's Next?

### For Developers

1. **Explore the API**
   - Visit http://localhost:8000/docs
   - Try different endpoints
   - Read the integration guide

2. **Integrate Your App**
   - Generate API key for your application
   - Follow the [Integration Guide](integration.md)
   - Start sending events

3. **Customize Dashboards**
   - Modify frontend components
   - Add new visualizations
   - Create custom filters

### For Product Teams

1. **Define Your Events**
   - What actions do you want to track?
   - What data should each event contain?
   - Create event types via API

2. **Set Up Accounts & Users**
   - Create accounts for your organization
   - Add team members
   - Configure permissions

3. **Monitor Usage**
   - Check the dashboard daily
   - Set up alerts (coming soon)
   - Make data-driven decisions

## 🔧 Development Workflow

### Making Changes

```bash
# Backend changes
cd backend
# Edit files
# Run tests
pytest

# Frontend changes
cd frontend
# Edit files
# Hot reload is automatic
npm run dev
```

### Adding New Event Types

```python
# Via API
import httpx

response = httpx.post(
    f"{API_URL}/applications/event-types",
    headers={"X-API-Key": API_KEY},
    json={
        "app_code": "resume_formatter",
        "event_code": "resume_downloaded",
        "event_name": "Resume Downloaded",
        "event_category": "output",
        "description": "User downloaded their formatted resume"
    }
)
```

### Database Migrations

```bash
# After changing models
cd backend
alembic revision --autogenerate -m "Add new field"
alembic upgrade head
```

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Windows - Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <process-id> /F

# Or use different port
uvicorn app.main:app --port 8001
```

### Database Connection Error

```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Check connection
psql -h localhost -U postgres -d analytics_hub
```

### Frontend Build Errors

```bash
# Clear node_modules and reinstall
cd frontend
rm -rf node_modules
npm install
```

### Cannot Find Module Errors

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

## 📚 Learn More

- [Architecture Deep Dive](architecture.md)
- [API Integration Guide](integration.md)
- [Data Models Documentation](data-models.md)
- [Deployment Guide](deployment.md)

## 💬 Get Help

- Check the documentation
- Review example code in `examples/`
- Open an issue on GitHub
- Contact the team

## 🎉 You're Ready!

Your Master Analytics Hub is up and running. Start integrating your applications and gaining insights from your data!

**Next Steps:**
1. Generate API keys for each application
2. Integrate event tracking
3. Monitor the dashboard
4. Make data-driven decisions

Happy analyzing! 📈
