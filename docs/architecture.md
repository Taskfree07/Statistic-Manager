# Architecture Deep Dive

## System Overview

The Master Analytics Hub is designed as a modern, scalable analytics platform following clean architecture principles and industry best practices.

## Design Principles

### 1. Clean Architecture (Hexagonal)

```
┌─────────────────────────────────────────────────┐
│               Presentation Layer                │
│              (FastAPI Routes)                   │
└──────────────────┬──────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────┐
│               Application Layer                 │
│            (Business Logic / Services)          │
└──────────────────┬──────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────┐
│               Domain Layer                      │
│              (Models / Schemas)                 │
└──────────────────┬──────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────┐
│            Infrastructure Layer                 │
│       (Database / Cache / External APIs)        │
└─────────────────────────────────────────────────┘
```

**Benefits:**
- Testability: Easy to mock dependencies
- Maintainability: Clear separation of concerns
- Flexibility: Swap implementations without changing business logic
- Scalability: Each layer can scale independently

### 2. Event-Driven Architecture

Events are the core data model:
- **Immutable**: Events are never modified, only added
- **Append-only**: Provides complete audit trail
- **Time-series optimized**: Uses TimescaleDB for efficient time-based queries

### 3. CQRS-Lite Pattern

Separate read and write models:
- **Writes**: Direct to events table (normalized)
- **Reads**: Use pre-computed aggregations (denormalized)
- **Benefit**: Fast analytics queries without impacting write performance

## Technology Stack Rationale

### Backend: Python + FastAPI

**Why Python:**
- Rich data science ecosystem
- Excellent async support
- Wide developer familiarity

**Why FastAPI:**
- Modern async framework
- Automatic API documentation (OpenAPI)
- Built-in validation (Pydantic)
- High performance (comparable to Node.js)

### Database: PostgreSQL + TimescaleDB

**Why PostgreSQL:**
- Proven reliability
- JSONB for flexible schema
- Strong consistency guarantees
- Rich SQL features

**Why TimescaleDB:**
- Automatic time-based partitioning
- Continuous aggregations
- Compression for old data
- Compatible with standard PostgreSQL tools

### Cache: Redis

**Why Redis:**
- In-memory speed
- Flexible data structures
- Built-in TTL support
- Pub/sub for real-time features

### Frontend: React + TypeScript

**Why React:**
- Component-based architecture
- Rich ecosystem
- Strong community

**Why TypeScript:**
- Type safety prevents runtime errors
- Better IDE support
- Self-documenting code

## Data Flow

### Event Ingestion Flow

```
External App
    ↓ (HTTP POST with API key)
API Gateway
    ↓ (Validate API key)
Authentication Layer
    ↓ (Verify event schema)
Validation Layer
    ↓ (Check idempotency)
Deduplication Layer
    ↓ (Insert event)
Database (events table)
    ↓ (Invalidate cache)
Cache Layer
    ↓ (Return success)
Response to App
```

**Performance Considerations:**
- Async I/O throughout
- Connection pooling (database & Redis)
- Batch support for bulk ingestion
- Idempotency keys prevent duplicates

### Analytics Query Flow

```
Dashboard
    ↓ (HTTP GET with filters)
API Gateway
    ↓ (Check authentication)
Auth Layer
    ↓ (Check cache)
Cache Layer (5-10 min TTL)
    ├─ HIT → Return cached data
    └─ MISS ↓
Query Aggregations Table
    ↓ (Process & format)
Business Logic Layer
    ↓ (Cache result)
Cache Layer
    ↓ (Return response)
Dashboard
```

**Optimization Strategies:**
- Multi-level caching (Redis + browser)
- Pre-computed aggregations
- Query result pagination
- Efficient indexes on common filters

## Scalability Strategies

### Horizontal Scaling

**API Servers:**
```
Load Balancer
    ├─ API Server 1
    ├─ API Server 2
    ├─ API Server 3
    └─ API Server N
```

All API servers are stateless and can be scaled independently.

**Database Scaling:**
```
Primary (Writes)
    ├─ Read Replica 1 (Analytics queries)
    ├─ Read Replica 2 (Dashboards)
    └─ Read Replica N
```

Separate analytics queries from write operations.

### Vertical Scaling

**Database:**
- Increase connection pool size
- Add more memory for caching
- Faster storage (NVMe SSDs)

**Redis:**
- Increase memory for larger cache
- Use Redis Cluster for sharding

### Data Lifecycle Management

```
Hot Data (0-7 days)
    ↓ (No compression, fastest queries)
Warm Data (7-90 days)
    ↓ (Compressed, still fast)
Cold Data (90 days - 2 years)
    ↓ (Highly compressed)
Archive (>2 years)
    → Move to S3/Blob Storage
```

**Benefits:**
- Reduced storage costs
- Maintained query performance
- Compliance with retention policies

## Security Architecture

### Defense in Depth

```
1. Network Layer
   - VPC/Private network
   - Security groups/Firewall
   - DDoS protection

2. Application Layer
   - API rate limiting
   - Input validation
   - CORS policies

3. Authentication Layer
   - OAuth2 (Microsoft)
   - JWT tokens
   - API keys (app-to-app)

4. Authorization Layer
   - Role-based access control (RBAC)
   - Resource-level permissions
   - Account isolation

5. Data Layer
   - Encrypted at rest
   - Encrypted in transit (TLS)
   - Database access controls
```

### API Key Management

**Generation:**
```python
# Generate secure random key
api_key = secrets.token_urlsafe(32)  # 256 bits

# Store hash only
key_hash = bcrypt.hash(api_key)

# Save prefix for lookup
key_prefix = api_key[:8]
```

**Verification:**
```python
# Fast lookup by prefix
api_key_record = db.get_by_prefix(key_prefix)

# Verify hash (constant time)
if bcrypt.verify(provided_key, api_key_record.hash):
    # Valid key
```

**Rotation:**
- Generate new key
- Transition period (both keys valid)
- Revoke old key
- Audit key usage

## Observability

### Three Pillars

**1. Logging**
- Structured logs (JSON format)
- Log levels (DEBUG, INFO, WARN, ERROR)
- Request tracing with correlation IDs
- Centralized log aggregation

**2. Metrics**
- Request rate, latency, error rate
- Database query performance
- Cache hit rate
- Resource utilization (CPU, memory, disk)

**3. Tracing**
- Distributed tracing (OpenTelemetry)
- Request flow visualization
- Performance bottleneck identification

### Monitoring Strategy

```
Application Metrics
    ↓
OpenTelemetry Collector
    ↓
Observability Platform
    ├─ Logs → Search & Analysis
    ├─ Metrics → Dashboards & Alerts
    └─ Traces → Performance Analysis
```

## Performance Optimization

### Database Optimization

**1. Indexing Strategy**
```sql
-- Time-based queries (most common)
CREATE INDEX idx_events_app_time ON events(app_id, event_time DESC);

-- User activity
CREATE INDEX idx_events_user_time ON events(user_id, event_time DESC);

-- JSONB queries
CREATE INDEX idx_events_data_gin ON events USING GIN(event_data);
```

**2. Query Optimization**
- Use EXPLAIN ANALYZE for slow queries
- Optimize JOIN operations
- Use LIMIT appropriately
- Avoid SELECT *

**3. Connection Pooling**
```python
# PgBouncer configuration
pool_mode = transaction
max_client_conn = 1000
default_pool_size = 25
```

### Caching Strategy

**Multi-level Cache:**

1. **Browser Cache** (1-5 minutes)
   - Static dashboard data
   - User preferences

2. **CDN Cache** (5-15 minutes)
   - Public dashboards
   - Static assets

3. **Application Cache** (5-10 minutes)
   - Analytics query results
   - Aggregation data

4. **Database Cache** (PostgreSQL shared_buffers)
   - Frequently accessed data
   - Index cache

### API Performance

**Async Everything:**
```python
# Async database queries
result = await db.execute(query)

# Async cache operations
cached = await cache.get(key)

# Async external API calls
response = await httpx.get(url)
```

**Parallel Processing:**
```python
# Execute multiple independent queries in parallel
results = await asyncio.gather(
    get_events_count(),
    get_active_users(),
    get_top_apps(),
)
```

## Disaster Recovery

### Backup Strategy

**Database:**
- Continuous WAL archiving
- Daily full backups
- Point-in-time recovery capability
- Cross-region backup replication

**Configuration:**
- Version controlled (Git)
- Secrets in vault (e.g., Azure Key Vault)
- Infrastructure as Code (Terraform)

### High Availability

**Database:**
- Primary + Synchronous Standby
- Automatic failover
- RPO: <1 minute
- RTO: <5 minutes

**Application:**
- Multi-zone deployment
- Health checks & auto-restart
- Graceful degradation

## Future Enhancements

### Phase 2 Features

1. **Real-time Analytics**
   - WebSocket connections
   - Live dashboard updates
   - Real-time alerts

2. **Machine Learning**
   - Anomaly detection
   - Usage predictions
   - Recommendation engine

3. **Advanced Visualizations**
   - Custom dashboards
   - Interactive charts
   - Export to BI tools

4. **Multi-tenancy**
   - Complete data isolation
   - Per-tenant customization
   - White-labeling support

### Scalability Roadmap

**10K events/sec → 100K events/sec:**
- Event streaming (Kafka/RabbitMQ)
- Materialized views
- Sharded database
- Separate analytics cluster

**100K events/sec → 1M+ events/sec:**
- Columnar database (ClickHouse)
- Lambda architecture
- Event sourcing with CQRS
- Distributed caching (Redis Cluster)
