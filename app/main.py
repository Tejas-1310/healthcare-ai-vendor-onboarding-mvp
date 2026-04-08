from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from datetime import datetime
import logging
import json
import os
from pathlib import Path
from typing import List

from app.models.schemas import (
    BatchSubmission,
    QAReport,
    VendorContract,
    BatchRequest,
    BatchResponse,
    ReportResponse,
)
from app.services.event_processor import EventProcessor
from app.integrations.kafka_client import KafkaClient
from app.config import settings

logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Healthcare Vendor Onboarding QA API",
    description="AI-assisted data quality validation for healthcare vendor onboarding",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    os.makedirs(settings.storage_path, exist_ok=True)
    os.makedirs(settings.contracts_path, exist_ok=True)
    os.makedirs(settings.reports_path, exist_ok=True)
    logger.info("Healthcare Vendor Onboarding QA API started")
    logger.info(f"Kafka enabled: {settings.kafka_enabled}")


@app.on_event("shutdown")
async def shutdown_event():
    KafkaClient.close()
    logger.info("API shutdown complete")


@app.get("/")
async def root():
    return {
        "service": "Healthcare Vendor Onboarding QA API",
        "version": "1.0.0",
        "status": "running",
        "kafka_enabled": settings.kafka_enabled
    }


@app.get("/runtime")
async def get_runtime_config():
    return {
        "kafka_enabled": settings.kafka_enabled,
        "kafka_bootstrap_servers": settings.kafka_bootstrap_servers if settings.kafka_enabled else None,
        "kafka_request_topic": settings.kafka_request_topic if settings.kafka_enabled else None,
        "kafka_report_topic": settings.kafka_report_topic if settings.kafka_enabled else None,
        "storage_path": settings.storage_path,
        "contracts_path": settings.contracts_path,
        "reports_path": settings.reports_path
    }


@app.post("/contracts", status_code=201)
async def register_contract(contract: VendorContract):
    try:
        contract.created_at = datetime.utcnow()
        contract.updated_at = datetime.utcnow()
        
        contract_file = Path(settings.contracts_path) / f"{contract.vendor_id}_{contract.feed_type}.json"
        
        with open(contract_file, 'w') as f:
            json.dump(contract.model_dump(mode='json'), f, indent=2, default=str)
        
        logger.info(f"Registered contract for {contract.vendor_id} - {contract.feed_type}")
        
        return {
            "message": "Contract registered successfully",
            "vendor_id": contract.vendor_id,
            "feed_type": contract.feed_type,
            "contract_file": str(contract_file)
        }
    except Exception as e:
        logger.error(f"Failed to register contract: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/contracts")
async def list_contracts():
    try:
        contracts_dir = Path(settings.contracts_path)
        if not contracts_dir.exists():
            return []
        
        contracts = []
        for contract_file in contracts_dir.glob("*.json"):
            try:
                with open(contract_file, 'r') as f:
                    contract_data = json.load(f)
                    contracts.append({
                        "vendor_id": contract_data["vendor_id"],
                        "vendor_name": contract_data["vendor_name"],
                        "feed_type": contract_data["feed_type"],
                        "version": contract_data["version"],
                        "created_at": contract_data.get("created_at")
                    })
            except Exception as e:
                logger.warning(f"Failed to load contract {contract_file}: {e}")
        
        return contracts
    except Exception as e:
        logger.error(f"Failed to list contracts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/contracts/{vendor_id}/{feed_type}")
async def get_contract(vendor_id: str, feed_type: str):
    try:
        contract = EventProcessor.load_contract(vendor_id, feed_type)
        return contract
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Contract not found")
    except Exception as e:
        logger.error(f"Failed to load contract: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/batches", response_model=BatchResponse)
async def submit_batch(batch: BatchSubmission):
    try:
        batch.submitted_at = datetime.utcnow()
        
        logger.info(f"Processing batch {batch.batch_id} from vendor {batch.vendor_id}")
        
        report = EventProcessor.process_batch(batch)
        
        logger.info(f"Batch {batch.batch_id} processed: {report.status}")
        
        return BatchResponse(
            request_id=batch.batch_id,
            batch_id=batch.batch_id,
            status="completed",
            message=f"Batch processed successfully. Status: {report.status}",
            report_id=batch.batch_id
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to process batch: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/batches/publish", response_model=BatchResponse)
async def publish_batch(batch: BatchSubmission):
    if not settings.kafka_enabled:
        raise HTTPException(
            status_code=503,
            detail="Kafka is not enabled. Use POST /batches for synchronous processing."
        )
    
    try:
        request_id = f"{batch.batch_id}_{datetime.utcnow().timestamp()}"
        
        batch_request = BatchRequest(
            request_id=request_id,
            vendor_id=batch.vendor_id,
            batch_id=batch.batch_id,
            feed_type=batch.feed_type,
            records=batch.records,
            metadata=batch.metadata
        )
        
        success = KafkaClient.publish_batch_request(batch_request.model_dump(mode='json'))
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to publish batch to Kafka")
        
        logger.info(f"Published batch {batch.batch_id} to Kafka")
        
        return BatchResponse(
            request_id=request_id,
            batch_id=batch.batch_id,
            status="queued",
            message="Batch published to processing queue successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to publish batch: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reports", response_model=List[ReportResponse])
async def list_reports():
    try:
        reports = EventProcessor.list_reports()
        
        return [
            ReportResponse(
                report_id=r["batch_id"],
                batch_id=r["batch_id"],
                vendor_id=r["vendor_id"],
                status=r["status"],
                critical_count=r["critical_count"],
                warning_count=r["warning_count"],
                summary="",
                generated_at=r["generated_at"]
            )
            for r in reports
        ]
    except Exception as e:
        logger.error(f"Failed to list reports: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reports/{batch_id}", response_model=QAReport)
async def get_report(batch_id: str):
    try:
        report = EventProcessor.load_report(batch_id)
        return report
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Report not found")
    except Exception as e:
        logger.error(f"Failed to load report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/seed/demo")
async def seed_demo_data():
    try:
        from app.utils.demo_data import create_demo_contract, create_clean_batch, create_bad_batch
        
        contract = create_demo_contract()
        await register_contract(contract)
        
        clean_batch = create_clean_batch()
        clean_response = await submit_batch(clean_batch)
        
        bad_batch = create_bad_batch()
        bad_response = await submit_batch(bad_batch)
        
        return {
            "message": "Demo data seeded successfully",
            "contract": f"{contract.vendor_id}_{contract.feed_type}",
            "clean_batch": clean_response.batch_id,
            "bad_batch": bad_response.batch_id
        }
    except Exception as e:
        logger.error(f"Failed to seed demo data: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
