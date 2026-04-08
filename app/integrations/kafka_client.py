import json
import logging
from typing import Optional, Callable
from app.config import settings

logger = logging.getLogger(__name__)

try:
    from kafka import KafkaProducer, KafkaConsumer
    from kafka.errors import KafkaError
    KAFKA_AVAILABLE = True
except ImportError:
    KAFKA_AVAILABLE = False
    KafkaProducer = None
    KafkaConsumer = None
    KafkaError = Exception


class KafkaClient:
    _producer: Optional[KafkaProducer] = None
    
    @classmethod
    def get_producer(cls) -> Optional[KafkaProducer]:
        if not settings.kafka_enabled or not KAFKA_AVAILABLE:
            return None
        
        if cls._producer is None:
            try:
                cls._producer = KafkaProducer(
                    bootstrap_servers=settings.kafka_bootstrap_servers,
                    value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8'),
                    acks='all',
                    retries=3
                )
                logger.info(f"Kafka producer connected to {settings.kafka_bootstrap_servers}")
            except KafkaError as e:
                logger.error(f"Failed to create Kafka producer: {e}")
                return None
        
        return cls._producer
    
    @classmethod
    def publish_batch_request(cls, request_data: dict) -> bool:
        producer = cls.get_producer()
        if not producer:
            logger.warning("Kafka not enabled or producer unavailable")
            return False
        
        try:
            future = producer.send(settings.kafka_request_topic, value=request_data)
            future.get(timeout=10)
            logger.info(f"Published batch request {request_data.get('batch_id')} to {settings.kafka_request_topic}")
            return True
        except Exception as e:
            logger.error(f"Failed to publish batch request: {e}")
            return False
    
    @classmethod
    def publish_report(cls, report_data: dict) -> bool:
        producer = cls.get_producer()
        if not producer:
            logger.warning("Kafka not enabled or producer unavailable")
            return False
        
        try:
            future = producer.send(settings.kafka_report_topic, value=report_data)
            future.get(timeout=10)
            logger.info(f"Published report for batch {report_data.get('batch_id')} to {settings.kafka_report_topic}")
            return True
        except Exception as e:
            logger.error(f"Failed to publish report: {e}")
            return False
    
    @classmethod
    def create_consumer(cls, topic: str, group_id: str) -> Optional[KafkaConsumer]:
        if not settings.kafka_enabled or not KAFKA_AVAILABLE:
            return None
        
        try:
            consumer = KafkaConsumer(
                topic,
                bootstrap_servers=settings.kafka_bootstrap_servers,
                group_id=group_id,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='earliest',
                enable_auto_commit=True
            )
            logger.info(f"Kafka consumer created for topic {topic}, group {group_id}")
            return consumer
        except KafkaError as e:
            logger.error(f"Failed to create Kafka consumer: {e}")
            return None
    
    @classmethod
    def consume_messages(cls, topic: str, group_id: str, callback: Callable):
        consumer = cls.create_consumer(topic, group_id)
        if not consumer:
            logger.error("Cannot start consumer - Kafka not available")
            return
        
        logger.info(f"Starting to consume messages from {topic}")
        
        try:
            for message in consumer:
                try:
                    callback(message.value)
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
        except KeyboardInterrupt:
            logger.info("Consumer interrupted")
        finally:
            consumer.close()
            logger.info("Consumer closed")
    
    @classmethod
    def close(cls):
        if cls._producer:
            cls._producer.close()
            logger.info("Kafka producer closed")
