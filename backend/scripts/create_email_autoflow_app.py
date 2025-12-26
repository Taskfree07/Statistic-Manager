"""
Create Email Autoflow application and generate API key.
"""

import asyncio
from sqlalchemy import select

from app.core.database import get_session_factory
from app.models.api_key import APIKey
from app.models.application import Application
from app.services.auth_service import generate_api_key


async def create_email_autoflow_app():
    """Create Email Autoflow app and generate API key."""
    # Initialize session factory
    session_factory = get_session_factory()

    async with session_factory() as db:
        print("🔍 Checking for existing email_autoflow application...")

        # Check if app already exists
        stmt = select(Application).where(Application.app_code == "email_autoflow")
        result = await db.execute(stmt)
        app = result.scalar_one_or_none()

        if app:
            print(f"✓ Application '{app.app_name}' already exists")
        else:
            # Create new application
            print("📱 Creating Email Autoflow application...")
            app = Application(
                app_code="email_autoflow",
                app_name="Email Autoflow",
                description="Email automation and tracking application",
                api_endpoint="https://email-autoflow.example.com/api",
            )
            db.add(app)
            await db.flush()
            print(f"✓ Created application: {app.app_name}")

        # Generate API key
        print("\n🔑 Generating API key...")
        api_key_str, key_hash, key_prefix = generate_api_key()

        # Save to database
        api_key = APIKey(
            app_id=app.id,
            key_name=f"{app.app_name} API Key - {key_prefix}",
            key_hash=key_hash,
            key_prefix=key_prefix,
            permissions=["write:events", "read:metrics"],
            rate_limit_per_minute=1000,
        )

        db.add(api_key)
        await db.commit()

        print("\n" + "="*70)
        print("✅ API Key generated successfully!")
        print("="*70)
        print(f"\nApplication: {app.app_name}")
        print(f"App Code: {app.app_code}")
        print(f"\nAPI Key: {api_key_str}")
        print(f"\n⚠️  IMPORTANT: Save this key securely!")
        print("   It cannot be retrieved again.")
        print("\n" + "="*70)
        print("\n📖 Integration Example:")
        print("="*70)
        print(f"""
# Python example:
import httpx
from datetime import datetime
import uuid

API_KEY = "{api_key_str}"
ANALYTICS_API = "http://localhost:8000/api/v1"

def track_event(event_code, event_data, user_email=None):
    response = httpx.post(
        f"{{ANALYTICS_API}}/events/ingest",
        headers={{
            "X-API-Key": API_KEY,
            "Content-Type": "application/json"
        }},
        json={{
            "event_code": event_code,
            "event_data": event_data,
            "email": user_email,
            "event_time": datetime.utcnow().isoformat(),
            "idempotency_key": f"{{event_code}}_{{uuid.uuid4()}}"
        }},
        timeout=5.0
    )
    return response.status_code == 201

# Track an email sent event
track_event(
    "email_sent",
    {{"recipient": "user@example.com", "template": "welcome", "status": "sent"}},
    "sender@example.com"
)
""")
        print("="*70)
        print("\n📝 Common event codes for email autoflow:")
        print("   - email_sent: When an email is sent")
        print("   - email_opened: When a user opens an email")
        print("   - email_clicked: When a user clicks a link in email")
        print("   - email_bounced: When an email bounces")
        print("   - email_unsubscribed: When a user unsubscribes")
        print("   - workflow_started: When an automation workflow starts")
        print("   - workflow_completed: When a workflow completes")
        print("\n🚀 Your Email Autoflow app is ready to track events!")


if __name__ == "__main__":
    asyncio.run(create_email_autoflow_app())
