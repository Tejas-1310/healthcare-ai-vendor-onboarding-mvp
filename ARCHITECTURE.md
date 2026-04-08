# Architecture Documentation

## System Overview

The Healthcare Vendor Onboarding QA MVP is a 3-layer validation system that automates data quality checks for third-party healthcare vendor data.

## Architecture Layers

### 1. Deterministic Validation Layer
**Purpose:** Rule-based validation of structure and business logic

**Components:**
- Schema validation (required fields, data types)
- Business rule validation (cross-field checks, date sequences)
- Reference validation (code sets, allowed values)
- Pattern matching (NPI format, member ID format)
- Duplicate detection

**Implementation:** `app/services/validator.py`

### 2. ML Anomaly Detection Layer
**Purpose:** Statistical analysis and drift detection

**Components:**
- Row count anomaly detection (z-score based)
- Null rate monitoring
- Distribution drift detection
- Unique value tracking
- Historical baseline comparison

**Implementation:** `app/services/anomaly.py`

### 3. AI Summary Layer
**Purpose:** Human-readable reporting and recommendations

**Components:**
- Executive summary generation
- Issue prioritization (critical/warning/info)
- Root cause suggestions
- Approval recommendations

**Implementation:** `app/services/summarizer.py`

## Data Flow

### Synchronous Flow (Local API)

```
Client Request
    ↓
POST /batches
    ↓
EventProcessor.process_batch()
    ↓
┌─────────────────────────────────┐
│ 1. Load Vendor Contract         │
│ 2. Run Validation Engine        │
│ 3. Generate Batch Profile       │
│ 4. Detect Anomalies             │
│ 5. Generate Summary             │
│ 6. Save Report                  │
└─────────────────────────────────┘
    ↓
Return QA Report
```

### Asynchronous Flow (Kafka)

```
Client Request
    ↓
POST /batches/publish
    ↓
Kafka Producer → vendor-batch-requests topic
    ↓
Kafka Worker (Consumer)
    ↓
EventProcessor.process_batch()
    ↓
Save Report Locally
    ↓
Kafka Producer → vendor-batch-reports topic
    ↓
Report Available via GET /reports
```

## Component Details

### FastAPI Application (`app/main.py`)

**Responsibilities:**
- HTTP endpoint management
- Request/response handling
- Kafka integration coordination
- Demo data seeding

**Key Endpoints:**
- Contract management: `/contracts`
- Batch submission: `/batches`, `/batches/publish`
- Report retrieval: `/reports`, `/reports/{batch_id}`

### Event Processor (`app/services/event_processor.py`)

**Responsibilities:**
- Orchestrates validation pipeline
- Loads vendor contracts
- Coordinates validator, profiler, anomaly detector
- Generates and saves reports

**Key Methods:**
- `process_batch()` - Main processing pipeline
- `load_contract()` - Contract retrieval
- `save_report()` - Report persistence
- `list_reports()` - Report listing

### Validation Engine (`app/services/validator.py`)

**Validation Types:**
1. **Schema Validation**
   - Missing columns
   - Extra columns
   - Required field presence

2. **Data Type Validation**
   - Integer/float/date/string checks
   - Type coercion attempts

3. **Business Rule Validation**
   - Cross-field rules (admit_date < discharge_date)
   - Referential integrity
   - Format patterns

4. **Value Validation**
   - Allowed value lists
   - Range checks (min/max)
   - Pattern matching (regex)

5. **Duplicate Detection**
   - Primary key uniqueness

### Batch Profiler (`app/services/profiler.py`)

**Metrics Collected:**
- Row count
- Column count
- Completeness % per field
- Null rates per field
- Unique value counts
- Numeric statistics (min, max, mean, median, std)
- Top values per field

### Anomaly Detector (`app/services/anomaly.py`)

**Detection Methods:**
1. **Z-Score Based**
   - Row count anomalies
   - Null rate spikes

2. **Percentage Change**
   - Unique count drift
   - Distribution shifts

**Historical Storage:**
- Maintains last 10 batch profiles per vendor/feed
- JSON file storage in `data/` directory
- Format: `{vendor_id}_{feed_type}_history.json`

### Kafka Integration (`app/integrations/kafka_client.py`)

**Producer Capabilities:**
- Publish batch requests
- Publish report events
- Configurable topics
- Retry logic

**Consumer Capabilities:**
- Subscribe to topics
- Message deserialization
- Callback-based processing
- Consumer group management

### Kafka Worker (`scripts/kafka_worker.py`)

**Responsibilities:**
- Consume batch requests from Kafka
- Process batches via EventProcessor
- Publish completion events
- Error handling and logging

## Data Models

### Core Models (`app/models/schemas.py`)

**VendorContract:**
- Vendor metadata
- Field definitions
- Business rules
- Primary keys

**BatchSubmission:**
- Vendor ID
- Batch ID
- Records (list of dicts)
- Metadata

**QAReport:**
- Validation findings
- Anomaly findings
- Batch profile
- Summary and status
- Counts (critical/warning/info)

## Storage Strategy

### Current (MVP)
- **Contracts:** JSON files in `app/contracts/`
- **Reports:** JSON files in `reports/`
- **History:** JSON files in `data/`

### Production Ready
- **Contracts:** PostgreSQL table
- **Reports:** PostgreSQL with JSONB columns
- **History:** Time-series database or PostgreSQL
- **Audit Trail:** Separate audit table

## Scalability Considerations

### Horizontal Scaling
- Multiple Kafka workers
- Partition by vendor_id
- Load balancer for API

### Vertical Scaling
- Batch size limits
- Streaming validation for large files
- Async processing for heavy workloads

### Performance Optimization
- Pandas vectorization
- Batch profiling caching
- Contract caching
- Connection pooling

## Security & Compliance

### HIPAA Considerations
- Encryption at rest (for PHI/ePHI)
- Encryption in transit (HTTPS/TLS)
- Access controls (RBAC)
- Audit logging
- De-identification support

### Current Implementation
- No authentication (add OAuth2/JWT for production)
- No encryption (add for production)
- Basic logging (enhance for audit trail)

### Production Requirements
- API authentication
- Role-based access control
- Encrypted storage
- Audit trail with user tracking
- Business Associate Agreements (BAAs)

## Monitoring & Observability

### Recommended Metrics
- Batch processing time
- Validation failure rate
- Anomaly detection rate
- Kafka lag
- API response time

### Logging Strategy
- Structured logging (JSON)
- Log levels: INFO, WARNING, ERROR
- Correlation IDs for tracing
- Centralized log aggregation

## Deployment Options

### Local Development
```bash
uvicorn app.main:app --reload
```

### Docker Compose (Local Kafka)
```bash
docker compose -f docker-compose.local-kafka.yml up
```

### Production Deployment
- **AWS:** ECS/EKS + MSK (Kafka) + RDS (PostgreSQL)
- **Azure:** AKS + Event Hubs + PostgreSQL
- **GCP:** GKE + Pub/Sub + Cloud SQL

## Extension Points

### Add New Validation Rules
1. Update `VendorContract.business_rules`
2. Implement rule logic in `validator.py`
3. Add tests

### Add New Anomaly Checks
1. Add method to `AnomalyDetector`
2. Update `detect_anomalies()` to call new method
3. Add tests

### Add New Data Sources
1. Create ingestion adapter
2. Convert to `BatchSubmission` format
3. Call `EventProcessor.process_batch()`

### Add LLM Integration
1. Add LLM client (OpenAI, Azure OpenAI)
2. Enhance `QASummarizer` with LLM calls
3. Add prompt templates
4. Implement safety guardrails

## Testing Strategy

### Unit Tests
- Validator logic
- Profiler calculations
- Anomaly detection algorithms

### Integration Tests
- API endpoints
- End-to-end batch processing
- Kafka message flow

### Test Coverage
```bash
pytest tests/ --cov=app --cov-report=html
```

## Future Enhancements

1. **PostgreSQL Integration**
   - Replace JSON file storage
   - Add query capabilities
   - Enable analytics

2. **React Dashboard**
   - Analyst review UI
   - Batch comparison views
   - Trend visualization

3. **Advanced ML**
   - Isolation Forest for outliers
   - Clustering for pattern detection
   - Time-series forecasting

4. **LLM Integration**
   - Root cause analysis
   - Vendor communication drafts
   - Intelligent rule suggestions

5. **Dead Letter Queue**
   - Failed batch handling
   - Retry mechanisms
   - Error categorization
