# Data Models & Schema Design

## 🎯 Design Principles

1. **Normalized for integrity, denormalized for performance**
2. **Event-sourcing pattern for audit trail**
3. **Time-series optimization for analytics queries**
4. **JSONB for extensibility without schema changes**
5. **Composite indexes for common query patterns**

## 📊 Core Schema

### 1. Applications Registry

```sql
CREATE TABLE applications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    app_code VARCHAR(50) UNIQUE NOT NULL, -- 'resume_formatter', 'recruiter_suite', etc.
    app_name VARCHAR(100) NOT NULL,
    description TEXT,
    api_endpoint VARCHAR(255),
    api_key_hash VARCHAR(255), -- For authenticating app API calls
    is_active BOOLEAN DEFAULT true,
    metadata JSONB DEFAULT '{}', -- App-specific config
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_applications_code ON applications(app_code);
CREATE INDEX idx_applications_active ON applications(is_active);
```

### 2. Accounts (Organizations/Companies)

```sql
CREATE TABLE accounts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_code VARCHAR(100) UNIQUE NOT NULL,
    account_name VARCHAR(200) NOT NULL,
    account_type VARCHAR(50), -- 'enterprise', 'team', 'individual'
    subscription_tier VARCHAR(50), -- 'free', 'pro', 'enterprise'
    microsoft_tenant_id VARCHAR(100), -- Azure AD Tenant ID
    is_active BOOLEAN DEFAULT true,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_accounts_code ON accounts(account_code);
CREATE INDEX idx_accounts_tenant ON accounts(microsoft_tenant_id);
```

### 3. Users

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id UUID REFERENCES accounts(id) ON DELETE CASCADE,
    microsoft_user_id VARCHAR(100) UNIQUE NOT NULL, -- Azure AD User ID
    email VARCHAR(255) NOT NULL,
    display_name VARCHAR(200),
    role VARCHAR(50) DEFAULT 'user', -- 'admin', 'manager', 'user', 'viewer'
    is_active BOOLEAN DEFAULT true,
    metadata JSONB DEFAULT '{}',
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_users_account ON users(account_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_ms_id ON users(microsoft_user_id);
CREATE INDEX idx_users_role ON users(role);
```

### 4. Event Types (Metric Definitions)

```sql
CREATE TABLE event_types (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id UUID REFERENCES applications(id) ON DELETE CASCADE,
    event_code VARCHAR(100) NOT NULL, -- 'resume_formatted', 'offer_checked'
    event_name VARCHAR(200) NOT NULL,
    event_category VARCHAR(50), -- 'output', 'feature_usage', 'interaction'
    description TEXT,
    schema_definition JSONB, -- Expected payload structure
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(app_id, event_code)
);

CREATE INDEX idx_event_types_app ON event_types(app_id);
CREATE INDEX idx_event_types_code ON event_types(event_code);
CREATE INDEX idx_event_types_category ON event_types(event_category);
```

### 5. Events (Core Analytics Data) - TimescaleDB Hypertable

```sql
CREATE TABLE events (
    id UUID DEFAULT gen_random_uuid(),
    event_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    app_id UUID NOT NULL REFERENCES applications(id),
    event_type_id UUID NOT NULL REFERENCES event_types(id),
    account_id UUID NOT NULL REFERENCES accounts(id),
    user_id UUID REFERENCES users(id),
    
    -- Event payload
    event_data JSONB DEFAULT '{}', -- Flexible event-specific data
    
    -- Contextual information
    session_id VARCHAR(100),
    ip_address INET,
    user_agent TEXT,
    
    -- Metadata
    idempotency_key VARCHAR(100), -- Prevent duplicate events
    source_system VARCHAR(50), -- Which system sent this event
    
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Convert to TimescaleDB hypertable for time-series optimization
SELECT create_hypertable('events', 'event_time');

-- Indexes for common query patterns
CREATE INDEX idx_events_app_time ON events(app_id, event_time DESC);
CREATE INDEX idx_events_account_time ON events(account_id, event_time DESC);
CREATE INDEX idx_events_user_time ON events(user_id, event_time DESC);
CREATE INDEX idx_events_type_time ON events(event_type_id, event_time DESC);
CREATE INDEX idx_events_session ON events(session_id);
CREATE UNIQUE INDEX idx_events_idempotency ON events(idempotency_key);
CREATE INDEX idx_events_data_gin ON events USING GIN(event_data); -- For JSONB queries
```

### 6. Aggregated Metrics (Pre-computed for Performance)

```sql
CREATE TABLE metric_aggregations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    metric_date DATE NOT NULL,
    granularity VARCHAR(20) NOT NULL, -- 'hour', 'day', 'week', 'month'
    
    app_id UUID REFERENCES applications(id),
    event_type_id UUID REFERENCES event_types(id),
    account_id UUID REFERENCES accounts(id),
    user_id UUID REFERENCES users(id),
    
    -- Aggregated values
    event_count BIGINT DEFAULT 0,
    unique_users INTEGER DEFAULT 0,
    unique_sessions INTEGER DEFAULT 0,
    
    -- Statistical measures
    aggregated_data JSONB DEFAULT '{}', -- App-specific aggregations
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    UNIQUE(metric_date, granularity, app_id, event_type_id, account_id, user_id)
);

CREATE INDEX idx_aggregations_date ON metric_aggregations(metric_date DESC);
CREATE INDEX idx_aggregations_app ON metric_aggregations(app_id, metric_date DESC);
CREATE INDEX idx_aggregations_account ON metric_aggregations(account_id, metric_date DESC);
```

### 7. API Keys (For App-to-App Communication)

```sql
CREATE TABLE api_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    app_id UUID REFERENCES applications(id) ON DELETE CASCADE,
    key_name VARCHAR(100) NOT NULL,
    key_hash VARCHAR(255) NOT NULL, -- bcrypt hash
    key_prefix VARCHAR(20) NOT NULL, -- First few chars for identification
    
    permissions JSONB DEFAULT '[]', -- ['write:events', 'read:metrics']
    rate_limit_per_minute INTEGER DEFAULT 1000,
    
    is_active BOOLEAN DEFAULT true,
    last_used_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_api_keys_app ON api_keys(app_id);
CREATE INDEX idx_api_keys_prefix ON api_keys(key_prefix);
```

### 8. Audit Log

```sql
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    log_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    actor_type VARCHAR(50) NOT NULL, -- 'user', 'system', 'api_key'
    actor_id UUID NOT NULL,
    
    action VARCHAR(100) NOT NULL, -- 'create', 'update', 'delete', 'access'
    resource_type VARCHAR(50) NOT NULL, -- 'event', 'user', 'account'
    resource_id UUID,
    
    details JSONB DEFAULT '{}',
    ip_address INET,
    
    created_at TIMESTAMPTZ DEFAULT NOW()
);

SELECT create_hypertable('audit_logs', 'log_time');
CREATE INDEX idx_audit_actor ON audit_logs(actor_type, actor_id, log_time DESC);
CREATE INDEX idx_audit_resource ON audit_logs(resource_type, resource_id);
```

## 📊 App-Specific Event Schemas

### Resume Formatter Events

```json
{
  "event_type": "resume_formatted",
  "event_data": {
    "format_type": "professional|modern|creative",
    "input_pages": 2,
    "output_pages": 1,
    "processing_time_ms": 1250,
    "features_used": ["spell_check", "ats_optimization"],
    "success": true
  }
}
```

### Recruiter Suite Events

```json
// Salary Prediction
{
  "event_type": "salary_predicted",
  "event_data": {
    "job_title": "Software Engineer",
    "location": "San Francisco, CA",
    "experience_years": 5,
    "predicted_salary": 150000,
    "confidence_score": 0.85
  }
}

// Resume Processed
{
  "event_type": "resume_processed",
  "event_data": {
    "resume_id": "uuid",
    "ats_score": 85,
    "keywords_matched": 12,
    "missing_keywords": ["docker", "kubernetes"]
  }
}

// Job Pipeline
{
  "event_type": "job_pipeline_updated",
  "event_data": {
    "resume_id": "uuid",
    "job_count": 5,
    "stages": {
      "applied": 3,
      "interview": 1,
      "offer": 1
    }
  }
}

// Email Activity
{
  "event_type": "email_sent",
  "event_data": {
    "email_type": "follow_up|initial|thank_you",
    "recipient_type": "recruiter|hiring_manager",
    "template_used": "template_name"
  }
}
```

### Offer Letter Compliance Events

```json
{
  "event_type": "offer_letter_checked",
  "event_data": {
    "document_id": "uuid",
    "compliance_score": 75,
    "issues_found": 3,
    "issue_categories": ["missing_clause", "ambiguous_language"],
    "edits_suggested": 5,
    "processing_time_ms": 2000
  }
}
```

### Referral System Events

```json
{
  "event_type": "referral_request_sent",
  "event_data": {
    "referral_id": "uuid",
    "company": "Google",
    "position": "Senior SWE",
    "contact_method": "linkedin|email|phone",
    "template_used": "template_name"
  }
}

{
  "event_type": "referral_response_received",
  "event_data": {
    "referral_id": "uuid",
    "response_type": "accepted|declined|no_response",
    "response_time_hours": 24
  }
}
```

## 🔍 Common Query Patterns

### 1. App Usage Over Time
```sql
SELECT 
    DATE_TRUNC('day', event_time) as date,
    COUNT(*) as event_count,
    COUNT(DISTINCT user_id) as unique_users
FROM events
WHERE app_id = ?
    AND event_time >= ?
    AND event_time < ?
GROUP BY DATE_TRUNC('day', event_time)
ORDER BY date;
```

### 2. Top Users by Activity
```sql
SELECT 
    u.display_name,
    u.email,
    COUNT(*) as event_count,
    COUNT(DISTINCT DATE(e.event_time)) as active_days
FROM events e
JOIN users u ON e.user_id = u.id
WHERE e.app_id = ?
    AND e.event_time >= ?
GROUP BY u.id, u.display_name, u.email
ORDER BY event_count DESC
LIMIT 20;
```

### 3. Feature Usage Breakdown
```sql
SELECT 
    et.event_name,
    COUNT(*) as usage_count,
    COUNT(DISTINCT e.user_id) as unique_users
FROM events e
JOIN event_types et ON e.event_type_id = et.id
WHERE e.app_id = ?
    AND e.event_time >= ?
GROUP BY et.event_name
ORDER BY usage_count DESC;
```

### 4. Account-wise Comparison
```sql
SELECT 
    a.account_name,
    COUNT(*) as total_events,
    COUNT(DISTINCT e.user_id) as active_users,
    COUNT(DISTINCT DATE(e.event_time)) as active_days
FROM events e
JOIN accounts a ON e.account_id = a.id
WHERE e.app_id = ?
    AND e.event_time >= ?
GROUP BY a.account_name
ORDER BY total_events DESC;
```

## 🚀 Performance Optimizations

1. **TimescaleDB Hypertables**: Automatic partitioning by time
2. **Continuous Aggregations**: Pre-compute common metrics
3. **Compression**: Compress old data (>30 days)
4. **Data Retention**: Archive events older than 2 years
5. **Connection Pooling**: PgBouncer for connection management
6. **Read Replicas**: Separate analytics queries from writes

## 🔄 Data Lifecycle

```
Events Ingestion → Hot Storage (7 days) → Warm Storage (90 days) → 
Cold Storage (2 years) → Archive (Compressed S3/Blob)
```

## 📐 Extensibility

Adding a new app:
1. Insert into `applications` table
2. Define `event_types` for the app
3. Apps send events to `/api/v1/events` endpoint
4. Analytics automatically available in dashboards

No schema changes needed for new event types or custom metrics!
