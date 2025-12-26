"""
Generate a new API key for an application.
"""

import asyncio
import sys

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.api_key import APIKey
from app.models.application import Application
from app.services.auth_service import generate_api_key


async def generate_key_for_app(app_code: str):
    """Generate API key for application."""
    async with AsyncSessionLocal() as db:
        # Get application
        stmt = select(Application).where(Application.app_code == app_code)
        result = await db.execute(stmt)
        app = result.scalar_one_or_none()

        if not app:
            print(f"❌ Application '{app_code}' not found")
            print("\nAvailable applications:")
            
            stmt = select(Application)
            result = await db.execute(stmt)
            apps = result.scalars().all()
            
            for a in apps:
                print(f"  - {a.app_code}: {a.app_name}")
            
            return

        # Generate API key
        api_key_str, key_hash, key_prefix = generate_api_key()

        # Save to database
        api_key = APIKey(
            app_id=app.id,
            key_name=f"{app.app_name} API Key - {api_key_prefix}",
            key_hash=key_hash,
            key_prefix=key_prefix,
            permissions=["write:events", "read:metrics"],
            rate_limit_per_minute=1000,
        )

        db.add(api_key)
        await db.commit()

        print(f"✅ API Key generated for {app.app_name}")
        print(f"\nAPI Key: {api_key_str}")
        print(f"\n⚠️  Save this key securely! It cannot be retrieved again.")
        print(f"\nExample usage:")
        print(f"""curl -X POST http://localhost:8000/api/v1/events/ingest \\
  -H "X-API-Key: {api_key_str}" \\
  -H "Content-Type: application/json" \\
  -d '{{"event_code": "example_event", "event_data": {{}}, "email": "user@example.com"}}'""")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_api_key.py <app_code>")
        print("\nExample: python generate_api_key.py resume_formatter")
        sys.exit(1)

    app_code = sys.argv[1]
    asyncio.run(generate_key_for_app(app_code))
