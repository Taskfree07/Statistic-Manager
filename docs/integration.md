# API Integration Guide

## Overview

This guide explains how to integrate your application with the Master Analytics Hub to track usage and metrics.

## Authentication

All API requests must be authenticated using an API key in the `X-API-Key` header.

### Getting Your API Key

1. Contact the Analytics Hub administrator
2. Request an API key for your application
3. Store the API key securely (environment variable, secrets manager, etc.)

### Using the API Key

```python
import httpx

API_KEY = "your-api-key-here"
ANALYTICS_API = "https://analytics-hub.example.com/api/v1"

headers = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

response = httpx.post(
    f"{ANALYTICS_API}/events/ingest",
    headers=headers,
    json={...}
)
```

## Event Ingestion

### Single Event

Send events one at a time for real-time tracking:

```python
import httpx
from datetime import datetime

def track_event(event_code: str, event_data: dict, user_email: str = None):
    """Track a single event."""
    payload = {
        "event_code": event_code,
        "event_data": event_data,
        "email": user_email,
        "event_time": datetime.utcnow().isoformat(),
        "idempotency_key": f"{event_code}_{datetime.utcnow().timestamp()}"
    }
    
    response = httpx.post(
        f"{ANALYTICS_API}/events/ingest",
        headers=headers,
        json=payload,
        timeout=5.0
    )
    
    if response.status_code == 201:
        print(f"Event tracked: {response.json()}")
    else:
        print(f"Error: {response.status_code} - {response.text}")

# Example: Track resume formatting
track_event(
    event_code="resume_formatted",
    event_data={
        "format_type": "professional",
        "input_pages": 2,
        "output_pages": 1,
        "processing_time_ms": 1250
    },
    user_email="user@example.com"
)
```

### Batch Events

For bulk ingestion (up to 1000 events at once):

```python
def track_events_batch(events: list):
    """Track multiple events in batch."""
    payload = {"events": events}
    
    response = httpx.post(
        f"{ANALYTICS_API}/events/ingest/batch",
        headers=headers,
        json=payload,
        timeout=30.0
    )
    
    result = response.json()
    print(f"Ingested: {result['data']['ingested']}, Skipped: {result['data']['skipped']}")

# Example: Batch tracking
events = [
    {
        "event_code": "resume_formatted",
        "event_data": {"format_type": "modern"},
        "email": "user1@example.com"
    },
    {
        "event_code": "resume_formatted",
        "event_data": {"format_type": "creative"},
        "email": "user2@example.com"
    }
]

track_events_batch(events)
```

## Event Schemas by Application

### Resume Formatter

#### resume_formatted
```json
{
  "event_code": "resume_formatted",
  "event_data": {
    "format_type": "professional|modern|creative",
    "input_pages": 2,
    "output_pages": 1,
    "processing_time_ms": 1250,
    "features_used": ["spell_check", "ats_optimization"],
    "success": true
  },
  "email": "user@example.com"
}
```

### Recruiter Suite

#### salary_predicted
```json
{
  "event_code": "salary_predicted",
  "event_data": {
    "job_title": "Software Engineer",
    "location": "San Francisco, CA",
    "experience_years": 5,
    "predicted_salary": 150000,
    "confidence_score": 0.85
  },
  "email": "recruiter@example.com"
}
```

#### resume_processed
```json
{
  "event_code": "resume_processed",
  "event_data": {
    "resume_id": "uuid-here",
    "ats_score": 85,
    "keywords_matched": 12,
    "missing_keywords": ["docker", "kubernetes"]
  },
  "email": "recruiter@example.com"
}
```

#### job_pipeline_updated
```json
{
  "event_code": "job_pipeline_updated",
  "event_data": {
    "resume_id": "uuid-here",
    "job_count": 5,
    "stages": {
      "applied": 3,
      "interview": 1,
      "offer": 1
    }
  },
  "email": "user@example.com"
}
```

#### email_sent
```json
{
  "event_code": "email_sent",
  "event_data": {
    "email_type": "follow_up|initial|thank_you",
    "recipient_type": "recruiter|hiring_manager",
    "template_used": "template_name"
  },
  "email": "user@example.com"
}
```

### Offer Letter Compliance

#### offer_letter_checked
```json
{
  "event_code": "offer_letter_checked",
  "event_data": {
    "document_id": "uuid-here",
    "compliance_score": 75,
    "issues_found": 3,
    "issue_categories": ["missing_clause", "ambiguous_language"],
    "edits_suggested": 5,
    "processing_time_ms": 2000
  },
  "email": "hr@example.com"
}
```

### Referral System

#### referral_request_sent
```json
{
  "event_code": "referral_request_sent",
  "event_data": {
    "referral_id": "uuid-here",
    "company": "Google",
    "position": "Senior SWE",
    "contact_method": "linkedin|email|phone",
    "template_used": "template_name"
  },
  "email": "user@example.com"
}
```

#### referral_response_received
```json
{
  "event_code": "referral_response_received",
  "event_data": {
    "referral_id": "uuid-here",
    "response_type": "accepted|declined|no_response",
    "response_time_hours": 24
  },
  "email": "user@example.com"
}
```

## Best Practices

### 1. Use Idempotency Keys

Always include `idempotency_key` to prevent duplicate events:

```python
import uuid
from datetime import datetime

idempotency_key = f"{event_code}_{user_id}_{int(datetime.utcnow().timestamp())}"
```

### 2. Handle Errors Gracefully

Don't let analytics failures break your app:

```python
def track_event_safe(event_code: str, event_data: dict):
    """Track event with error handling."""
    try:
        response = httpx.post(
            f"{ANALYTICS_API}/events/ingest",
            headers=headers,
            json={...},
            timeout=5.0
        )
        response.raise_for_status()
    except Exception as e:
        # Log error but don't crash the app
        print(f"Analytics tracking failed: {e}")
```

### 3. Use Async Tracking

Don't block user requests:

```python
import asyncio
import httpx

async def track_event_async(event_code: str, event_data: dict):
    """Track event asynchronously."""
    async with httpx.AsyncClient() as client:
        try:
            await client.post(
                f"{ANALYTICS_API}/events/ingest",
                headers=headers,
                json={...},
                timeout=5.0
            )
        except Exception as e:
            print(f"Async tracking failed: {e}")

# In your endpoint
@app.post("/format-resume")
async def format_resume(data: ResumeData):
    result = process_resume(data)
    
    # Track async (don't await)
    asyncio.create_task(track_event_async("resume_formatted", {...}))
    
    return result
```

### 4. Batch When Possible

For background jobs or bulk operations, use batch ingestion:

```python
# Collect events during processing
events = []

for item in items:
    process_item(item)
    events.append({
        "event_code": "item_processed",
        "event_data": {...}
    })

# Send in batch
if events:
    track_events_batch(events)
```

### 5. Include Context

Add useful metadata to event_data:

```python
event_data = {
    # Core metrics
    "processing_time_ms": 1250,
    "success": True,
    
    # Context
    "feature_flags": {"new_algorithm": True},
    "user_tier": "premium",
    "session_duration_seconds": 300,
    
    # Error info (if failed)
    "error_code": None,
    "error_message": None
}
```

## Rate Limits

- **Single events**: 1000 requests/minute per API key
- **Batch events**: 100 requests/minute, max 1000 events per batch

## Error Codes

| Code | Meaning | Action |
|------|---------|--------|
| 201 | Success | Event ingested |
| 400 | Bad Request | Check event schema |
| 401 | Unauthorized | Check API key |
| 404 | Not Found | Event type doesn't exist |
| 429 | Rate Limited | Slow down requests |
| 500 | Server Error | Retry with backoff |

## Testing

Test your integration in development:

```python
# Use test API key and endpoint
API_KEY = "test-api-key"
ANALYTICS_API = "http://localhost:8000/api/v1"

# Send test event
track_event("test_event", {"test": True})
```

## Support

For help:
- API Documentation: `https://analytics-hub.example.com/docs`
- Support: `analytics-support@example.com`
- Status Page: `https://status.analytics-hub.example.com`
