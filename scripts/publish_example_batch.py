import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models.schemas import BatchRequest
from app.integrations.kafka_client import KafkaClient
from app.config import settings


def main():
    if not settings.kafka_enabled:
        print("Error: Kafka is not enabled. Set KAFKA_ENABLED=true")
        sys.exit(1)
    
    sample_records = [
        {
            "member_id": "M123456",
            "claim_id": "CLM001",
            "provider_npi": "1234567890",
            "diagnosis_code": "E11.9",
            "procedure_code": "99213",
            "claim_amount": 150.00,
            "admit_date": "2024-01-15",
            "discharge_date": "2024-01-16",
            "place_of_service": "11"
        },
        {
            "member_id": "M123457",
            "claim_id": "CLM002",
            "provider_npi": "1234567891",
            "diagnosis_code": "I10",
            "procedure_code": "99214",
            "claim_amount": 200.00,
            "admit_date": "2024-01-16",
            "discharge_date": "2024-01-17",
            "place_of_service": "11"
        }
    ]
    
    batch_request = BatchRequest(
        request_id=f"req_{datetime.utcnow().timestamp()}",
        vendor_id="acme_health",
        batch_id=f"batch_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
        feed_type="claims",
        records=sample_records,
        metadata={"source": "example_script"}
    )
    
    print(f"Publishing batch request: {batch_request.batch_id}")
    
    success = KafkaClient.publish_batch_request(batch_request.model_dump(mode='json'))
    
    if success:
        print(f"✓ Batch request published successfully")
        print(f"  Request ID: {batch_request.request_id}")
        print(f"  Batch ID: {batch_request.batch_id}")
        print(f"  Topic: {settings.kafka_request_topic}")
    else:
        print("✗ Failed to publish batch request")
        sys.exit(1)


if __name__ == "__main__":
    main()
