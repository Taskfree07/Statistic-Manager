# 🔌 Analytics Hub Integration Guide

## Overview
Connect your deployed applications to track user activity and see analytics in real-time.

---

## 📋 Integration Steps

### **Step 1: Generate an API Key**

Run this command in the backend directory:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python scripts\generate_api_key.py
```

This generates an API key like: `MAH_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

**⚠️ Keep this key secure!** Store it in environment variables, not in code.

---

### **Step 2: Integrate Into Your Application**

Here's how to send events from your application:

#### **Option A: Python Application (Flask/FastAPI/Django)**

```python
import httpx
from datetime import datetime
import uuid

# Configuration
ANALYTICS_API = "http://localhost:8000/api/v1"  # Change to your deployed URL
API_KEY = "MAH_your_api_key_here"

class AnalyticsTracker:
    """Track user events in your application."""
    
    def __init__(self, api_url: str, api_key: str):
        self.api_url = api_url
        self.headers = {
            "X-API-Key": api_key,
            "Content-Type": "application/json"
        }
    
    def track_event(
        self,
        event_code: str,
        event_data: dict,
        user_email: str = None,
        user_id: str = None
    ):
        """
        Track a single user event.
        
        Args:
            event_code: Unique identifier for the event type (e.g., "resume_formatted")
            event_data: Dictionary of additional event details
            user_email: User's email address (optional)
            user_id: User's Microsoft ID or unique identifier (optional)
        """
        try:
            payload = {
                "event_code": event_code,
                "event_data": event_data,
                "email": user_email,
                "microsoft_user_id": user_id,
                "event_time": datetime.utcnow().isoformat(),
                "idempotency_key": f"{event_code}_{uuid.uuid4()}"
            }
            
            response = httpx.post(
                f"{self.api_url}/events/ingest",
                headers=self.headers,
                json=payload,
                timeout=5.0
            )
            
            if response.status_code == 201:
                print(f"✓ Event tracked: {event_code}")
                return True
            else:
                print(f"✗ Error tracking event: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"✗ Exception tracking event: {e}")
            return False

# Initialize tracker
tracker = AnalyticsTracker(ANALYTICS_API, API_KEY)

# Example: Track when user formats a resume
@app.route('/format-resume', methods=['POST'])
def format_resume():
    user_email = request.json.get('email')
    
    # ... your resume formatting logic ...
    
    # Track the event
    tracker.track_event(
        event_code="resume_formatted",
        event_data={
            "format_type": "professional",
            "input_pages": 2,
            "output_pages": 1,
            "processing_time_ms": 1250,
            "template": "modern"
        },
        user_email=user_email
    )
    
    return {"status": "success"}
```

#### **Option B: JavaScript/Node.js Application**

```javascript
const axios = require('axios');

// Configuration
const ANALYTICS_API = 'http://localhost:8000/api/v1';
const API_KEY = 'MAH_your_api_key_here';

class AnalyticsTracker {
    constructor(apiUrl, apiKey) {
        this.apiUrl = apiUrl;
        this.headers = {
            'X-API-Key': apiKey,
            'Content-Type': 'application/json'
        };
    }
    
    async trackEvent(eventCode, eventData, userEmail = null, userId = null) {
        try {
            const payload = {
                event_code: eventCode,
                event_data: eventData,
                email: userEmail,
                microsoft_user_id: userId,
                event_time: new Date().toISOString(),
                idempotency_key: `${eventCode}_${Date.now()}_${Math.random()}`
            };
            
            const response = await axios.post(
                `${this.apiUrl}/events/ingest`,
                payload,
                { headers: this.headers, timeout: 5000 }
            );
            
            if (response.status === 201) {
                console.log(`✓ Event tracked: ${eventCode}`);
                return true;
            }
        } catch (error) {
            console.error(`✗ Error tracking event:`, error.message);
            return false;
        }
    }
}

// Initialize tracker
const tracker = new AnalyticsTracker(ANALYTICS_API, API_KEY);

// Example: Track button click in Express.js
app.post('/api/format-resume', async (req, res) => {
    const { email } = req.body;
    
    // ... your resume formatting logic ...
    
    // Track the event (don't wait for it to complete)
    tracker.trackEvent(
        'resume_formatted',
        {
            format_type: 'professional',
            input_pages: 2,
            output_pages: 1,
            processing_time_ms: 1250
        },
        email
    );
    
    res.json({ status: 'success' });
});
```

#### **Option C: React Frontend Tracking**

```javascript
// analytics.js - Create a utility file
import axios from 'axios';

const ANALYTICS_API = process.env.REACT_APP_ANALYTICS_API || 'http://localhost:8000/api/v1';
const API_KEY = process.env.REACT_APP_ANALYTICS_KEY;

export const trackEvent = async (eventCode, eventData, userEmail = null) => {
    try {
        await axios.post(
            `${ANALYTICS_API}/events/ingest`,
            {
                event_code: eventCode,
                event_data: eventData,
                email: userEmail,
                event_time: new Date().toISOString(),
                idempotency_key: `${eventCode}_${Date.now()}_${Math.random()}`
            },
            {
                headers: {
                    'X-API-Key': API_KEY,
                    'Content-Type': 'application/json'
                },
                timeout: 5000
            }
        );
    } catch (error) {
        // Fail silently in production, log in development
        if (process.env.NODE_ENV === 'development') {
            console.error('Analytics error:', error);
        }
    }
};

// Usage in React component
import { trackEvent } from './analytics';

function ResumeFormatter() {
    const handleFormatClick = async () => {
        // Your formatting logic...
        
        // Track the event
        trackEvent('resume_formatted', {
            format_type: 'professional',
            user_action: 'button_click'
        }, user.email);
    };
    
    return <button onClick={handleFormatClick}>Format Resume</button>;
}
```

---

### **Step 3: Define Your Event Types**

Create meaningful event codes for different actions:

| Event Code | Description | Example Data |
|------------|-------------|--------------|
| `user_signup` | User creates an account | `{source: "google", plan: "free"}` |
| `resume_formatted` | User formats resume | `{template: "modern", pages: 2}` |
| `job_applied` | User applies to job | `{job_id: "123", company: "ABC"}` |
| `feature_used` | User uses specific feature | `{feature: "salary_prediction", result: "success"}` |
| `page_view` | User views a page | `{page: "/dashboard", duration: 45}` |
| `error_occurred` | Application error | `{error_type: "validation", message: "..."}` |

**Best Practices:**
- Use lowercase with underscores: `resume_formatted` ✓, `ResumeFormatted` ✗
- Be specific: `resume_formatted` ✓, `action` ✗
- Include context in event_data: timestamps, values, metadata

---

### **Step 4: Track Different User Actions**

#### Track Page Views
```python
tracker.track_event(
    event_code="page_view",
    event_data={
        "page": "/dashboard",
        "referrer": "google.com",
        "session_duration": 120
    },
    user_email="user@example.com"
)
```

#### Track Feature Usage
```python
tracker.track_event(
    event_code="feature_used",
    event_data={
        "feature_name": "salary_predictor",
        "result": "success",
        "predicted_salary": 85000,
        "confidence": 0.89
    },
    user_email="user@example.com"
)
```

#### Track Errors
```python
tracker.track_event(
    event_code="error_occurred",
    event_data={
        "error_type": "validation_error",
        "error_message": "Invalid file format",
        "file_type": "docx",
        "severity": "low"
    },
    user_email="user@example.com"
)
```

#### Track Conversions
```python
tracker.track_event(
    event_code="subscription_purchased",
    event_data={
        "plan": "premium",
        "price": 29.99,
        "billing_cycle": "monthly",
        "payment_method": "credit_card"
    },
    user_email="user@example.com"
)
```

---

### **Step 5: Batch Event Tracking (For High Volume)**

If you have many events, use batch ingestion:

```python
def track_batch_events(events_list):
    """Send multiple events at once (up to 1000)."""
    try:
        payload = {
            "events": events_list
        }
        
        response = httpx.post(
            f"{ANALYTICS_API}/events/ingest/batch",
            headers=headers,
            json=payload,
            timeout=30.0
        )
        
        result = response.json()
        print(f"Ingested: {result['data']['ingested']}, Skipped: {result['data']['skipped']}")
        
    except Exception as e:
        print(f"Batch ingestion error: {e}")

# Example: Batch tracking
events = [
    {
        "event_code": "resume_formatted",
        "event_data": {"template": "modern"},
        "email": "user1@example.com",
        "event_time": "2025-12-22T10:30:00Z",
        "idempotency_key": "evt_001"
    },
    {
        "event_code": "job_applied",
        "event_data": {"job_id": "123"},
        "email": "user2@example.com",
        "event_time": "2025-12-22T10:31:00Z",
        "idempotency_key": "evt_002"
    }
]

track_batch_events(events)
```

---

## 🎯 Common Integration Patterns

### **Pattern 1: Middleware Tracking (Flask)**
```python
from flask import Flask, request, g
import time

app = Flask(__name__)

@app.before_request
def start_timer():
    g.start = time.time()

@app.after_request
def track_request(response):
    if hasattr(g, 'start'):
        duration = (time.time() - g.start) * 1000  # ms
        
        tracker.track_event(
            event_code="api_request",
            event_data={
                "endpoint": request.path,
                "method": request.method,
                "status_code": response.status_code,
                "duration_ms": duration
            },
            user_email=getattr(g, 'user_email', None)
        )
    
    return response
```

### **Pattern 2: Decorator Tracking**
```python
from functools import wraps

def track_function_call(event_code):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start = time.time()
            result = func(*args, **kwargs)
            duration = (time.time() - start) * 1000
            
            tracker.track_event(
                event_code=event_code,
                event_data={
                    "function": func.__name__,
                    "duration_ms": duration,
                    "success": True
                }
            )
            
            return result
        return wrapper
    return decorator

# Usage
@track_function_call("resume_processed")
def process_resume(file_path):
    # Your processing logic
    return formatted_resume
```

### **Pattern 3: Async Background Tracking**
```python
import asyncio

async def track_event_async(event_code, event_data, user_email=None):
    """Track event without blocking main thread."""
    loop = asyncio.get_event_loop()
    loop.run_in_executor(
        None,
        tracker.track_event,
        event_code,
        event_data,
        user_email
    )

# Usage - fires and forgets
await track_event_async("user_login", {"method": "google"}, user_email)
```

---

## 📊 Viewing Analytics

Once your application is sending events, you'll see them in the Analytics Hub:

1. **Dashboard** - Real-time overview of today's activity
2. **Applications** - Per-app metrics and user counts
3. **Analytics** - Detailed time-series charts and trends

The system automatically:
- ✅ Counts unique users per day/week/month
- ✅ Aggregates event counts
- ✅ Tracks active days per application
- ✅ Identifies top users and features
- ✅ Prevents duplicate events (via idempotency_key)

---

## 🔒 Security Best Practices

1. **Never commit API keys** - Use environment variables
2. **Use HTTPS in production** - Encrypt data in transit
3. **Rate limit your tracking** - Don't overwhelm the API
4. **Handle failures gracefully** - Analytics shouldn't break your app
5. **Sanitize sensitive data** - Don't send passwords, tokens, PII

---

## 🐛 Troubleshooting

### **Events not showing up?**
- Check API key is correct
- Verify backend is running: `http://localhost:8000/docs`
- Check network requests in browser DevTools
- Verify event_code matches registered event types

### **Getting 401 errors?**
- API key might be invalid or missing
- Check `X-API-Key` header is set correctly

### **Getting 500 errors?**
- Check backend logs: `docker logs analytics-postgres`
- Verify database is running: `docker ps`
- Check payload format matches schema

---

## 📞 Support

For issues or questions:
- Check API docs: http://localhost:8000/docs
- Review backend logs
- Contact Analytics Hub admin

---

## 🚀 Quick Start Example

Here's a complete working example:

```python
# analytics_example.py
import httpx
from datetime import datetime
import uuid

API_KEY = "MAH_your_key_here"
ANALYTICS_API = "http://localhost:8000/api/v1"

def track_user_action(action, user_email, data):
    try:
        response = httpx.post(
            f"{ANALYTICS_API}/events/ingest",
            headers={
                "X-API-Key": API_KEY,
                "Content-Type": "application/json"
            },
            json={
                "event_code": action,
                "event_data": data,
                "email": user_email,
                "event_time": datetime.utcnow().isoformat(),
                "idempotency_key": f"{action}_{uuid.uuid4()}"
            },
            timeout=5.0
        )
        
        if response.status_code == 201:
            print(f"✓ Tracked: {action} for {user_email}")
        else:
            print(f"✗ Error: {response.status_code}")
            
    except Exception as e:
        print(f"✗ Exception: {e}")

# Test it!
track_user_action(
    action="resume_formatted",
    user_email="test@example.com",
    data={
        "template": "professional",
        "pages": 2,
        "format": "pdf"
    }
)
```

Run this and check your Analytics Hub dashboard!
