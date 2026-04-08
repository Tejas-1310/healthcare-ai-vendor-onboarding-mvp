# Quick Start Guide

## Installation

### 1. Create Virtual Environment

```bash
cd healthcare_ai_vendor_onboarding_mvp
python -m venv .venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create Environment File

```bash
copy .env.example .env
```

Edit `.env` if needed (default values work for local development).

## Running Locally (API Only)

### Start the API Server

```bash
uvicorn app.main:app --reload
```

The API will be available at: http://127.0.0.1:8000

### Access API Documentation

Open your browser to: http://127.0.0.1:8000/docs

### Quick Demo

1. **Seed demo data:**
   - Go to http://127.0.0.1:8000/docs
   - Find `POST /seed/demo`
   - Click "Try it out" → "Execute"

2. **View reports:**
   - Find `GET /reports`
   - Click "Try it out" → "Execute"

3. **View detailed report:**
   - Copy a `batch_id` from the reports list
   - Find `GET /reports/{batch_id}`
   - Paste the batch_id and execute

## Running with Kafka (Full Pipeline)

### Prerequisites

- Docker Desktop installed and running

### Start Full Stack

```bash
docker compose -f docker-compose.local-kafka.yml up --build
```

This starts:
- Zookeeper (port 2181)
- Kafka (port 9092)
- Kafka UI (port 8080)
- API Server (port 8000)
- Worker (background)

### Access Services

- **API Docs:** http://127.0.0.1:8000/docs
- **Kafka UI:** http://127.0.0.1:8080

### Kafka Demo Flow

1. **Register contract** (via API docs or curl):
```bash
curl -X POST "http://127.0.0.1:8000/seed/demo"
```

2. **Publish batch to Kafka:**
```bash
python scripts/publish_example_batch.py
```

3. **Monitor in Kafka UI:**
   - Open http://127.0.0.1:8080
   - View topics: `vendor-batch-requests` and `vendor-batch-reports`
   - See messages flowing through

4. **Check reports:**
```bash
curl http://127.0.0.1:8000/reports
```

## Running Tests

```bash
pytest tests/ -v
```

Expected output:
```
tests/test_api.py::test_root PASSED
tests/test_api.py::test_register_contract PASSED
tests/test_validator.py::test_validator_clean_data PASSED
...
```

## Project Structure

```
healthcare_ai_vendor_onboarding_mvp/
├── app/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration settings
│   ├── models/
│   │   └── schemas.py          # Pydantic models
│   ├── services/
│   │   ├── validator.py        # Validation engine
│   │   ├── profiler.py         # Batch profiling
│   │   ├── anomaly.py          # Anomaly detection
│   │   ├── summarizer.py       # QA summary generation
│   │   └── event_processor.py  # Core processing logic
│   ├── integrations/
│   │   └── kafka_client.py     # Kafka integration
│   └── utils/
│       └── demo_data.py        # Demo data generators
├── scripts/
│   ├── kafka_worker.py         # Kafka consumer worker
│   └── publish_example_batch.py # Example publisher
├── tests/                      # Test suite
├── examples/                   # Example JSON files
├── data/                       # Historical data (auto-created)
├── reports/                    # Generated reports (auto-created)
└── requirements.txt            # Python dependencies
```

## API Endpoints

### Contracts
- `POST /contracts` - Register vendor contract
- `GET /contracts` - List all contracts
- `GET /contracts/{vendor_id}/{feed_type}` - Get specific contract

### Batches
- `POST /batches` - Submit batch for synchronous processing
- `POST /batches/publish` - Publish batch to Kafka (async)

### Reports
- `GET /reports` - List all reports
- `GET /reports/{batch_id}` - Get specific report

### Utilities
- `GET /` - Health check
- `GET /runtime` - Runtime configuration
- `POST /seed/demo` - Seed demo data

## Next Steps

1. **Customize vendor contracts** in `app/contracts/`
2. **Add real business rules** to your contracts
3. **Integrate with your data sources** (S3, SFTP, etc.)
4. **Add authentication** for production use
5. **Deploy to cloud** (AWS, Azure, GCP)

## Troubleshooting

### Port Already in Use
```bash
# Change port in command
uvicorn app.main:app --reload --port 8001
```

### Kafka Connection Issues
```bash
# Check Docker containers
docker ps

# View logs
docker compose -f docker-compose.local-kafka.yml logs -f
```

### Import Errors
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Support

For issues or questions, check:
- API documentation at `/docs`
- README.md for architecture details
- Example files in `examples/`
