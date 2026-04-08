import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
from app.models.schemas import (
    BatchSubmission,
    QAReport,
    VendorContract,
    Severity,
)
from app.services.validator import ValidationEngine
from app.services.profiler import BatchProfiler
from app.services.anomaly import AnomalyDetector
from app.services.summarizer import QASummarizer
from app.config import settings


class EventProcessor:
    @staticmethod
    def load_contract(vendor_id: str, feed_type: str) -> VendorContract:
        contract_file = Path(settings.contracts_path) / f"{vendor_id}_{feed_type}.json"
        
        if not contract_file.exists():
            raise FileNotFoundError(f"Contract not found for vendor {vendor_id}, feed {feed_type}")
        
        with open(contract_file, 'r') as f:
            contract_data = json.load(f)
            return VendorContract(**contract_data)
    
    @staticmethod
    def process_batch(batch: BatchSubmission) -> QAReport:
        contract = EventProcessor.load_contract(batch.vendor_id, batch.feed_type)
        
        validator = ValidationEngine(contract)
        validation_findings = validator.validate_batch(batch.records)
        
        profiler = BatchProfiler()
        batch_profile = profiler.profile_batch(batch.records)
        
        anomaly_detector = AnomalyDetector(batch.vendor_id, batch.feed_type)
        anomaly_findings = anomaly_detector.detect_anomalies(batch_profile)
        
        summarizer = QASummarizer()
        summary = summarizer.generate_summary(
            validation_findings,
            anomaly_findings,
            batch_profile
        )
        status = summarizer.determine_status(validation_findings, anomaly_findings)
        
        critical_count = sum(
            1 for f in validation_findings + anomaly_findings 
            if f.severity == Severity.CRITICAL
        )
        warning_count = sum(
            1 for f in validation_findings + anomaly_findings 
            if f.severity == Severity.WARNING
        )
        info_count = sum(
            1 for f in validation_findings + anomaly_findings 
            if f.severity == Severity.INFO
        )
        
        report = QAReport(
            batch_id=batch.batch_id,
            vendor_id=batch.vendor_id,
            feed_type=batch.feed_type,
            status=status,
            validation_findings=validation_findings,
            anomaly_findings=anomaly_findings,
            batch_profile=batch_profile,
            summary=summary,
            critical_count=critical_count,
            warning_count=warning_count,
            info_count=info_count,
            generated_at=datetime.utcnow()
        )
        
        EventProcessor.save_report(report)
        
        return report
    
    @staticmethod
    def save_report(report: QAReport):
        os.makedirs(settings.reports_path, exist_ok=True)
        
        report_file = Path(settings.reports_path) / f"{report.batch_id}_report.json"
        
        with open(report_file, 'w') as f:
            json.dump(report.model_dump(mode='json'), f, indent=2, default=str)
    
    @staticmethod
    def load_report(batch_id: str) -> QAReport:
        report_file = Path(settings.reports_path) / f"{batch_id}_report.json"
        
        if not report_file.exists():
            raise FileNotFoundError(f"Report not found for batch {batch_id}")
        
        with open(report_file, 'r') as f:
            report_data = json.load(f)
            return QAReport(**report_data)
    
    @staticmethod
    def list_reports() -> list:
        reports_dir = Path(settings.reports_path)
        if not reports_dir.exists():
            return []
        
        reports = []
        for report_file in reports_dir.glob("*_report.json"):
            try:
                with open(report_file, 'r') as f:
                    report_data = json.load(f)
                    reports.append({
                        "batch_id": report_data["batch_id"],
                        "vendor_id": report_data["vendor_id"],
                        "status": report_data["status"],
                        "critical_count": report_data["critical_count"],
                        "warning_count": report_data["warning_count"],
                        "generated_at": report_data["generated_at"]
                    })
            except Exception:
                continue
        
        return sorted(reports, key=lambda x: x["generated_at"], reverse=True)
