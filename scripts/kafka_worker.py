import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models.schemas import BatchSubmission, BatchRequest
from app.services.event_processor import EventProcessor
from app.integrations.kafka_client import KafkaClient
from app.config import settings

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def process_batch_request(message_data: dict):
    try:
        batch_request = BatchRequest(**message_data)
        
        logger.info(f"Processing batch request {batch_request.request_id} for batch {batch_request.batch_id}")
        
        batch_submission = BatchSubmission(
            vendor_id=batch_request.vendor_id,
            batch_id=batch_request.batch_id,
            feed_type=batch_request.feed_type,
            records=batch_request.records,
            metadata=batch_request.metadata,
            submitted_at=batch_request.timestamp
        )
        
        report = EventProcessor.process_batch(batch_submission)
        
        logger.info(f"Batch {batch_request.batch_id} processed successfully. Status: {report.status}")
        
        report_event = {
            "request_id": batch_request.request_id,
            "batch_id": report.batch_id,
            "vendor_id": report.vendor_id,
            "status": report.status,
            "critical_count": report.critical_count,
            "warning_count": report.warning_count,
            "summary": report.summary,
            "generated_at": str(report.generated_at)
        }
        
        KafkaClient.publish_report(report_event)
        
        logger.info(f"Report published for batch {batch_request.batch_id}")
        
    except Exception as e:
        logger.error(f"Failed to process batch request: {e}", exc_info=True)


def main():
    if not settings.kafka_enabled:
        logger.error("Kafka is not enabled. Set KAFKA_ENABLED=true in environment.")
        sys.exit(1)
    
    logger.info("Starting Kafka worker...")
    logger.info(f"Kafka servers: {settings.kafka_bootstrap_servers}")
    logger.info(f"Request topic: {settings.kafka_request_topic}")
    logger.info(f"Report topic: {settings.kafka_report_topic}")
    logger.info(f"Consumer group: {settings.kafka_consumer_group}")
    
    try:
        KafkaClient.consume_messages(
            topic=settings.kafka_request_topic,
            group_id=settings.kafka_consumer_group,
            callback=process_batch_request
        )
    except KeyboardInterrupt:
        logger.info("Worker stopped by user")
    except Exception as e:
        logger.error(f"Worker failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
