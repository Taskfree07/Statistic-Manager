# Deployment Guide

## Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **PostgreSQL 15+** with TimescaleDB extension
- **Redis 7+**
- **Docker & Docker Compose** (optional but recommended)

## Environment Setup

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env

# Edit .env with your configuration
notepad .env
```

**Required Environment Variables:**

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/analytics_hub

# Redis
REDIS_URL=redis://localhost:6379/0

# Security
JWT_SECRET_KEY=your-super-secret-key-here

# Microsoft Azure AD
AZURE_AD_TENANT_ID=your-tenant-id
AZURE_AD_CLIENT_ID=your-client-id
AZURE_AD_CLIENT_SECRET=your-client-secret
```

### 2. Database Setup

**Option A: Using Docker**

```bash
# Start PostgreSQL + TimescaleDB
docker run -d \
  --name analytics-postgres \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=analytics_hub \
  -p 5432:5432 \
  timescale/timescaledb:latest-pg15

# Start Redis
docker run -d \
  --name analytics-redis \
  -p 6379:6379 \
  redis:7-alpine
```

**Option B: Native Installation**

Install PostgreSQL 15 and TimescaleDB extension:

```sql
-- Connect to PostgreSQL
CREATE DATABASE analytics_hub;
\c analytics_hub
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
```

### 3. Run Database Migrations

```bash
cd backend

# Initialize Alembic (first time only)
alembic upgrade head

# Generate new migration (after model changes)
alembic revision --autogenerate -m "description"
```

### 4. Seed Initial Data (Optional)

```python
# backend/scripts/seed_data.py
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.models.application import Application
from app.models.event_type import EventType

async def seed():
    async with AsyncSessionLocal() as db:
        # Create applications
        apps = [
            Application(
                app_code="resume_formatter",
                app_name="Resume Formatter",
                description="Helps users format resumes"
            ),
            Application(
                app_code="recruiter_suite",
                app_name="Recruiter Suite",
                description="End-to-end recruiting toolkit"
            ),
            Application(
                app_code="offer_compliance",
                app_name="Offer Letter Compliance",
                description="Checks legality/compliance of offer letters"
            ),
            Application(
                app_code="referral_system",
                app_name="Referral System",
                description="Helps users contact people for referrals"
            ),
        ]
        
        db.add_all(apps)
        await db.commit()
        
        print("✓ Seeded applications")

if __name__ == "__main__":
    asyncio.run(seed())
```

Run: `python scripts/seed_data.py`

### 5. Start Backend Server

```bash
cd backend

# Development
uvicorn app.main:app --reload --port 8000

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 6. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
copy .env.example .env

# Edit .env
notepad .env
```

**.env Configuration:**

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

### 7. Start Frontend Server

```bash
cd frontend

# Development
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Docker Deployment

### Full Stack with Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  postgres:
    image: timescale/timescaledb:latest-pg15
    environment:
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: analytics_hub
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:${DB_PASSWORD}@postgres:5432/analytics_hub
      REDIS_URL: redis://redis:6379/0
      JWT_SECRET_KEY: ${JWT_SECRET_KEY}
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:80"
    depends_on:
      - backend

volumes:
  postgres_data:
  redis_data:
```

**Backend Dockerfile:**

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Run migrations and start server
CMD alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**Frontend Dockerfile:**

```dockerfile
# frontend/Dockerfile
FROM node:18-alpine as build

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm ci

# Build application
COPY . .
RUN npm run build

# Production image
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**Start everything:**

```bash
docker-compose up -d
```

## Production Deployment

### Azure Deployment

**1. Azure Container Apps (Recommended)**

```bash
# Login to Azure
az login

# Create resource group
az group create --name analytics-hub-rg --location eastus

# Create Container Apps environment
az containerapp env create \
  --name analytics-hub-env \
  --resource-group analytics-hub-rg \
  --location eastus

# Create PostgreSQL
az postgres flexible-server create \
  --resource-group analytics-hub-rg \
  --name analytics-hub-db \
  --location eastus \
  --admin-user adminuser \
  --admin-password <password> \
  --sku-name Standard_D2s_v3

# Create Redis
az redis create \
  --resource-group analytics-hub-rg \
  --name analytics-hub-redis \
  --location eastus \
  --sku Basic \
  --vm-size c0

# Deploy backend container
az containerapp create \
  --name analytics-hub-backend \
  --resource-group analytics-hub-rg \
  --environment analytics-hub-env \
  --image youracr.azurecr.io/analytics-hub-backend:latest \
  --target-port 8000 \
  --ingress external \
  --env-vars DATABASE_URL=<connection-string> REDIS_URL=<redis-url>

# Deploy frontend container
az containerapp create \
  --name analytics-hub-frontend \
  --resource-group analytics-hub-rg \
  --environment analytics-hub-env \
  --image youracr.azurecr.io/analytics-hub-frontend:latest \
  --target-port 80 \
  --ingress external
```

**2. Azure Kubernetes Service (AKS)**

```bash
# Create AKS cluster
az aks create \
  --resource-group analytics-hub-rg \
  --name analytics-hub-aks \
  --node-count 3 \
  --enable-managed-identity \
  --generate-ssh-keys

# Deploy with Helm/kubectl
kubectl apply -f k8s/
```

### AWS Deployment

**1. AWS ECS Fargate**

```bash
# Push images to ECR
aws ecr create-repository --repository-name analytics-hub-backend
aws ecr create-repository --repository-name analytics-hub-frontend

# Build and push
docker build -t analytics-hub-backend ./backend
docker tag analytics-hub-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/analytics-hub-backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/analytics-hub-backend:latest

# Create ECS cluster and services
# (Use AWS Console or CloudFormation/Terraform)
```

**2. AWS RDS + ElastiCache**

- RDS PostgreSQL with TimescaleDB (if available) or use EC2
- ElastiCache for Redis
- Application Load Balancer
- CloudWatch for monitoring

## Monitoring & Observability

### Application Monitoring

```python
# Use Application Insights (Azure) or CloudWatch (AWS)
# Already integrated via OpenTelemetry

# Azure Application Insights
OTEL_EXPORTER_ENDPOINT=https://your-app-insights.azure.com

# AWS CloudWatch
# Install AWS OTEL collector
```

### Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# API health
curl http://localhost:8000/api/v1/health
```

### Database Maintenance

```sql
-- Vacuum and analyze regularly
VACUUM ANALYZE events;

-- Monitor table sizes
SELECT 
  schemaname,
  tablename,
  pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Check TimescaleDB compression
SELECT * FROM timescaledb_information.compression_settings;
```

## Security Checklist

- [ ] Change all default passwords
- [ ] Use HTTPS in production
- [ ] Enable firewall rules
- [ ] Set up VPC/Private network
- [ ] Rotate API keys regularly
- [ ] Enable database encryption at rest
- [ ] Set up automated backups
- [ ] Configure rate limiting
- [ ] Enable CORS properly
- [ ] Use secrets manager for sensitive data

## Backup & Recovery

```bash
# Database backup
pg_dump -h localhost -U postgres analytics_hub > backup.sql

# Restore
psql -h localhost -U postgres analytics_hub < backup.sql

# Automated backups (Azure)
az postgres flexible-server backup create \
  --resource-group analytics-hub-rg \
  --name analytics-hub-db \
  --backup-name daily-backup
```

## Troubleshooting

### Common Issues

**1. Database connection fails**
```bash
# Check PostgreSQL is running
docker ps | grep postgres

# Test connection
psql -h localhost -U postgres -d analytics_hub
```

**2. Redis connection fails**
```bash
# Check Redis is running
docker ps | grep redis

# Test connection
redis-cli ping
```

**3. Frontend can't connect to backend**
- Check CORS settings in backend
- Verify API_BASE_URL in frontend .env
- Check network/firewall rules

**4. High latency**
- Check database query performance
- Review cache hit rates
- Monitor resource usage (CPU, memory)

## Performance Tuning

### Database

```sql
-- Increase shared buffers
ALTER SYSTEM SET shared_buffers = '4GB';

-- Increase work memory
ALTER SYSTEM SET work_mem = '50MB';

-- Reload configuration
SELECT pg_reload_conf();
```

### Backend

```python
# Increase worker count
uvicorn app.main:app --workers 4

# Use gunicorn + uvicorn workers
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Redis

```bash
# Increase maxmemory
redis-cli CONFIG SET maxmemory 2gb
redis-cli CONFIG SET maxmemory-policy allkeys-lru
```

## Maintenance

### Regular Tasks

**Daily:**
- Monitor error logs
- Check system health
- Review metrics dashboards

**Weekly:**
- Review slow queries
- Check disk space
- Analyze cache performance

**Monthly:**
- Rotate API keys
- Update dependencies
- Review access logs
- Database vacuum/analyze

**Quarterly:**
- Security audit
- Performance review
- Capacity planning
- Backup testing
