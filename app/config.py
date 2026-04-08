from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_request_topic: str = "vendor-batch-requests"
    kafka_report_topic: str = "vendor-batch-reports"
    kafka_consumer_group: str = "vendor-qa-workers"
    kafka_enabled: bool = False
    
    storage_path: str = "./data"
    contracts_path: str = "./app/contracts"
    reports_path: str = "./reports"
    
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
