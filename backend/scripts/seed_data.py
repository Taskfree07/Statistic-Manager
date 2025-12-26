"""
Seed initial data for the Analytics Hub.
Creates sample applications, accounts, and event types.
"""

import asyncio
import uuid
from datetime import datetime

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.account import Account
from app.models.api_key import APIKey
from app.models.application import Application
from app.models.event_type import EventType
from app.models.user import User
from app.services.auth_service import generate_api_key


async def seed_data():
    """Seed initial data."""
    async with AsyncSessionLocal() as db:
        print("🌱 Seeding Analytics Hub data...")

        # Create default account
        print("\n📊 Creating default account...")
        account = Account(
            account_code="default",
            account_name="Default Organization",
            account_type="enterprise",
            subscription_tier="pro",
            microsoft_tenant_id="default-tenant",
        )
        db.add(account)
        await db.flush()
        print(f"✓ Created account: {account.account_name}")

        # Create sample user
        print("\n👤 Creating sample user...")
        user = User(
            account_id=account.id,
            microsoft_user_id="sample-user-001",
            email="admin@example.com",
            display_name="Admin User",
            role="admin",
        )
        db.add(user)
        await db.flush()
        print(f"✓ Created user: {user.email}")

        # Create applications
        print("\n📱 Creating applications...")
        
        apps_data = [
            {
                "app_code": "resume_formatter",
                "app_name": "Resume Formatter",
                "description": "Helps users format and optimize their resumes for ATS systems",
                "api_endpoint": "https://resume-formatter.example.com/api",
            },
            {
                "app_code": "recruiter_suite",
                "app_name": "Recruiter Suite",
                "description": "End-to-end recruiting toolkit with salary prediction, resume optimization, and job pipeline",
                "api_endpoint": "https://recruiter-suite.example.com/api",
            },
            {
                "app_code": "offer_compliance",
                "app_name": "Offer Letter Compliance",
                "description": "Checks legality and compliance of offer letters, suggests edits",
                "api_endpoint": "https://offer-compliance.example.com/api",
            },
            {
                "app_code": "referral_system",
                "app_name": "Referral System",
                "description": "Helps users contact people for job referrals",
                "api_endpoint": "https://referral-system.example.com/api",
            },
        ]

        apps = []
        for app_data in apps_data:
            app = Application(**app_data)
            db.add(app)
            apps.append(app)
            print(f"  ✓ {app.app_name}")

        await db.flush()

        # Create event types for each application
        print("\n📋 Creating event types...")

        # Resume Formatter event types
        resume_formatter_events = [
            {
                "event_code": "resume_formatted",
                "event_name": "Resume Formatted",
                "event_category": "output",
                "description": "User successfully formatted their resume",
            },
        ]

        # Recruiter Suite event types
        recruiter_suite_events = [
            {
                "event_code": "salary_predicted",
                "event_name": "Salary Predicted",
                "event_category": "feature_usage",
                "description": "Salary prediction performed for a job title and location",
            },
            {
                "event_code": "resume_processed",
                "event_name": "Resume Processed",
                "event_category": "output",
                "description": "Resume processed through ATS optimizer",
            },
            {
                "event_code": "job_pipeline_updated",
                "event_name": "Job Pipeline Updated",
                "event_category": "interaction",
                "description": "Job pipeline status updated for a resume",
            },
            {
                "event_code": "email_sent",
                "event_name": "Email Sent",
                "event_category": "interaction",
                "description": "Email sent to recruiter or hiring manager",
            },
        ]

        # Offer Compliance event types
        offer_compliance_events = [
            {
                "event_code": "offer_letter_checked",
                "event_name": "Offer Letter Checked",
                "event_category": "output",
                "description": "Offer letter checked for compliance issues",
            },
        ]

        # Referral System event types
        referral_system_events = [
            {
                "event_code": "referral_request_sent",
                "event_name": "Referral Request Sent",
                "event_category": "interaction",
                "description": "Referral request sent to a contact",
            },
            {
                "event_code": "referral_response_received",
                "event_name": "Referral Response Received",
                "event_category": "interaction",
                "description": "Response received for a referral request",
            },
        ]

        # Map events to apps
        events_map = {
            "resume_formatter": resume_formatter_events,
            "recruiter_suite": recruiter_suite_events,
            "offer_compliance": offer_compliance_events,
            "referral_system": referral_system_events,
        }

        for app in apps:
            print(f"\n  {app.app_name}:")
            events_data = events_map.get(app.app_code, [])
            
            for event_data in events_data:
                event_type = EventType(app_id=app.id, **event_data)
                db.add(event_type)
                print(f"    ✓ {event_type.event_name}")

        await db.flush()

        # Generate API keys for each application
        print("\n🔑 Generating API keys...")
        
        api_keys_info = []
        for app in apps:
            api_key_str, key_hash, key_prefix = generate_api_key()
            
            api_key = APIKey(
                app_id=app.id,
                key_name=f"{app.app_name} API Key",
                key_hash=key_hash,
                key_prefix=key_prefix,
                permissions=["write:events", "read:metrics"],
                rate_limit_per_minute=1000,
            )
            db.add(api_key)
            
            api_keys_info.append({
                "app_name": app.app_name,
                "app_code": app.app_code,
                "api_key": api_key_str,
            })
            
            print(f"  ✓ {app.app_name}")

        await db.commit()

        # Print API keys
        print("\n" + "="*70)
        print("🎉 Seeding complete! Here are your API keys:")
        print("="*70)
        
        for info in api_keys_info:
            print(f"\n{info['app_name']} ({info['app_code']}):")
            print(f"API Key: {info['api_key']}")
            print(f"\nExample curl command:")
            print(f"""curl -X POST http://localhost:8000/api/v1/events/ingest \\
  -H "X-API-Key: {info['api_key']}" \\
  -H "Content-Type: application/json" \\
  -d '{{"event_code": "example_event", "event_data": {{}}, "email": "user@example.com"}}'""")

        print("\n" + "="*70)
        print("⚠️  IMPORTANT: Save these API keys securely!")
        print("   They cannot be retrieved again.")
        print("="*70)

        print("\n✅ All data seeded successfully!")
        print("\n📊 Summary:")
        print(f"   - Accounts: 1")
        print(f"   - Users: 1")
        print(f"   - Applications: {len(apps)}")
        print(f"   - Event Types: {sum(len(events_map[app.app_code]) for app in apps if app.app_code in events_map)}")
        print(f"   - API Keys: {len(api_keys_info)}")
        
        print("\n🚀 Your Analytics Hub is ready to use!")
        print("   Frontend: http://localhost:3000")
        print("   Backend API: http://localhost:8000")
        print("   API Docs: http://localhost:8000/docs")


if __name__ == "__main__":
    print("Starting data seeding process...\n")
    asyncio.run(seed_data())
