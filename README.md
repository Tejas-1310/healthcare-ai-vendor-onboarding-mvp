# Healthcare AI Vendor Onboarding MVP

AI-assisted healthcare vendor data quality validation system.

## Problem Statement

Third-party healthcare vendors send claims, member records, and provider files that require extensive manual QA before production use. This MVP automates:

- Schema and business rule validation
- Batch profiling and completeness checks
- Anomaly detection against historical patterns
- AI-generated QA summary reports

## Architecture

**3-Layer Validation System:**

1. **Deterministic validation** - Schema, required fields, formats, code sets
2. **ML anomaly detection** - Statistical drift, distribution changes, outliers
3. **LLM explanation** - Human-readable QA reports with root cause analysis

## Features

- JSON-first API design
- Vendor contract registration
- Batch validation pipeline
- Historical anomaly detection
- Executive QA summary generation
- Kafka event-driven processing
- Local and containerized deployment

## Quick Start

### Local API Only

```bash
cd healthcare_ai_vendor_onboarding_mvp
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Visit: http://127.0.0.1:8000/docs

### Full Kafka Pipeline

```bash
docker compose -f docker-compose.local-kafka.yml up --build
```

- API docs: http://127.0.0.1:8000/docs
- Kafka UI: http://127.0.0.1:8080

## Demo Flow

1. **Seed demo data**: `POST /seed/demo`
2. **View contracts**: `GET /contracts`
3. **Submit batch**: `POST /batches` (local) or `POST /batches/publish` (Kafka)
4. **View reports**: `GET /reports`

## Project Structure

```
app/
├── main.py                    # FastAPI entrypoint
├── config.py                  # Configuration
├── models/                    # Pydantic models
├── services/
│   ├── validator.py          # Rule engine
│   ├── profiler.py           # Batch profiling
│   ├── anomaly.py            # Drift detection
│   ├── summarizer.py         # QA summary generation
│   └── event_processor.py    # Sync/async bridge
├── integrations/
│   └── kafka_client.py       # Kafka producer/consumer
└── contracts/                 # Vendor contract JSONs

scripts/
├── kafka_worker.py           # Event consumer worker
└── publish_example_batch.py  # Kafka publisher demo

examples/
├── clean_batch.json          # Valid sample data
└── bad_batch.json            # Invalid sample data

tests/                        # Test suite
```

## Key Files

- `app/main.py` - API endpoints
- `app/services/event_processor.py` - Core processing logic
- `app/integrations/kafka_client.py` - Kafka integration
- `scripts/kafka_worker.py` - Background worker
- `docker-compose.local-kafka.yml` - Local stack

## Tech Stack

- **Backend**: FastAPI + Python
- **Validation**: Pandas, NumPy
- **Anomaly Detection**: scikit-learn
- **Event Streaming**: Kafka
- **Storage**: JSON files (PostgreSQL-ready)
- **Containerization**: Docker

## Testing

```bash
pytest tests/ -v
```

## Next Steps for Production

- [ ] Add PostgreSQL for persistent storage
- [ ] Implement dead-letter queue for failed batches
- [ ] Add React analyst dashboard
- [ ] Configure Kafka topic partitioning by vendor
- [ ] Add real healthcare code sets (ICD-10, CPT)
- [ ] Implement RBAC and audit trails
- [ ] Add encryption for PHI/ePHI
- [ ] Deploy to AWS/Azure with HIPAA compliance

## Compliance Notes

This MVP is designed with HIPAA Security Rule principles:

- Audit logging for all validation actions
- Human review before batch rejection
- Explainable rule-based evidence
- De-identification support for model training

For production use with PHI/ePHI, implement:
- Encryption in transit and at rest
- Least-privilege access controls
- Business Associate Agreements (BAAs)
- NIST AI RMF governance framework

## License

MIT
