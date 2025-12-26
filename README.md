# Master Statistics & Analytics Hub

A comprehensive analytics platform that aggregates and visualizes usage data from all internal applications.

## 🎯 Overview

This Master Analytics Hub serves as the central intelligence system for our product ecosystem, tracking usage, performance, and adoption across all internal apps.

## 📊 Tracked Applications

1. **Resume Formatter** - Resume formatting analytics
2. **Recruiter Suite** - End-to-end recruiting toolkit metrics
3. **Offer Letter Compliance** - Compliance checking statistics
4. **Referral System** - Referral network analytics

## 🏗️ Architecture

### Technology Stack
- **Backend**: Python 3.11+ with FastAPI
- **Database**: PostgreSQL 15+ with TimescaleDB extension
- **Cache**: Redis 7+
- **Frontend**: React 18 + TypeScript + Recharts
- **Authentication**: Microsoft Entra ID (Azure AD)
- **Observability**: OpenTelemetry + Structured Logging

### Architecture Pattern
```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                        │
│              Dashboard • Analytics • Filters                │
└──────────────────────┬──────────────────────────────────────┘
                       │ REST API
┌──────────────────────▼──────────────────────────────────────┐
│                   API Gateway Layer                         │
│          FastAPI • Auth • Rate Limiting                     │
└──────────┬──────────────────────────────┬──────────────────┘
           │                              │
┌──────────▼──────────┐      ┌───────────▼──────────────────┐
│  Ingestion Service  │      │   Analytics Service          │
│  • Event Collection │      │   • Query Engine             │
│  • Validation       │      │   • Aggregations             │
│  • Normalization    │      │   • Time-series Analysis     │
└──────────┬──────────┘      └───────────┬──────────────────┘
           │                              │
┌──────────▼──────────────────────────────▼──────────────────┐
│              PostgreSQL + TimescaleDB                       │
│     Events • Metrics • Users • Accounts • Apps             │
└──────────────────────────────────────────────────────────────┘
           │
┌──────────▼──────────┐
│       Redis         │
│  Cache • Sessions   │
└─────────────────────┘
```

## 📁 Project Structure

```
statistics-analysis/
├── backend/
│   ├── app/
│   │   ├── api/              # API endpoints
│   │   ├── core/             # Core configuration
│   │   ├── models/           # Database models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Business logic
│   │   ├── repositories/     # Data access layer
│   │   └── utils/            # Utilities
│   ├── alembic/              # Database migrations
│   └── tests/                # Backend tests
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/            # Page components
│   │   ├── services/         # API clients
│   │   ├── hooks/            # Custom hooks
│   │   └── utils/            # Utilities
│   └── public/               # Static assets
├── docs/                     # Documentation
└── docker/                   # Docker configurations
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

### Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 🔐 Authentication

Uses Microsoft Entra ID (Azure AD) OAuth2 flow:
1. User initiates login
2. Redirected to Microsoft login
3. Token exchanged for session
4. Role-based access control applied

## 📊 Data Flow

### Event Ingestion
```
External App → POST /api/v1/events → Validation → Storage → Cache Invalidation
```

### Analytics Query
```
Dashboard → GET /api/v1/analytics → Cache Check → Aggregation → Response
```

## 🎯 Key Features

- **Real-time Metrics**: Live usage tracking across all apps
- **Time-series Analytics**: Trends, growth patterns, anomaly detection
- **Multi-dimensional Filtering**: By app, user, account, feature, date range
- **Role-based Access**: Granular permissions per account/user
- **Extensible Design**: Easy integration of new apps and metrics
- **High Performance**: Caching, query optimization, async operations

## 📈 Metrics Tracked

- **Usage Metrics**: Events, actions, features used
- **User Metrics**: Active users, retention, engagement
- **Performance Metrics**: Response times, error rates
- **Business Metrics**: Conversion, adoption, growth

## 🔒 Security

- OAuth2 authentication with Microsoft
- JWT-based session management
- Role-based access control (RBAC)
- API rate limiting
- Input validation and sanitization
- SQL injection prevention via ORM
- CORS configuration
- Secure headers (HSTS, CSP, etc.)

## 🛠️ Development

### Running Tests
```bash
# Backend
pytest backend/tests/ -v --cov

# Frontend
npm test
```

### Database Migrations
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## 📚 Documentation

- [Architecture Deep Dive](docs/architecture.md)
- [API Documentation](docs/api.md)
- [Data Models](docs/data-models.md)
- [Integration Guide](docs/integration.md)
- [Deployment Guide](docs/deployment.md)

## 🤝 Contributing

This is an internal project. Follow the development guidelines in `docs/contributing.md`.

## 📝 License

Internal use only - Proprietary
