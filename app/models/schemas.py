from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Literal
from datetime import datetime
from enum import Enum


class FieldType(str, Enum):
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    DATE = "date"
    BOOLEAN = "boolean"


class Severity(str, Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class FieldDefinition(BaseModel):
    name: str
    field_type: FieldType
    required: bool = True
    allowed_values: Optional[List[str]] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    pattern: Optional[str] = None
    description: Optional[str] = None


class BusinessRule(BaseModel):
    rule_id: str
    description: str
    rule_type: Literal["cross_field", "referential", "format", "range", "consistency"]
    severity: Severity
    fields: List[str]
    expression: Optional[str] = None


class VendorContract(BaseModel):
    vendor_id: str
    vendor_name: str
    feed_type: str
    version: str
    fields: List[FieldDefinition]
    business_rules: List[BusinessRule]
    primary_keys: List[str]
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class BatchSubmission(BaseModel):
    vendor_id: str
    batch_id: str
    feed_type: str
    records: List[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]] = None
    submitted_at: Optional[datetime] = None


class ValidationFinding(BaseModel):
    rule_id: str
    severity: Severity
    field: Optional[str] = None
    row_number: Optional[int] = None
    message: str
    actual_value: Optional[Any] = None
    expected_value: Optional[Any] = None


class AnomalyFinding(BaseModel):
    metric_name: str
    current_value: float
    historical_mean: Optional[float] = None
    historical_std: Optional[float] = None
    z_score: Optional[float] = None
    severity: Severity
    message: str


class BatchProfile(BaseModel):
    row_count: int
    column_count: int
    completeness: Dict[str, float]
    unique_counts: Dict[str, int]
    numeric_stats: Dict[str, Dict[str, float]]
    top_values: Dict[str, List[tuple]]
    null_rates: Dict[str, float]


class QAReport(BaseModel):
    batch_id: str
    vendor_id: str
    feed_type: str
    status: Literal["approved", "rejected", "review_required"]
    validation_findings: List[ValidationFinding]
    anomaly_findings: List[AnomalyFinding]
    batch_profile: BatchProfile
    summary: str
    critical_count: int
    warning_count: int
    info_count: int
    generated_at: datetime
    reviewer: Optional[str] = None
    review_notes: Optional[str] = None


class BatchRequest(BaseModel):
    request_id: str
    vendor_id: str
    batch_id: str
    feed_type: str
    records: List[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class BatchResponse(BaseModel):
    request_id: str
    batch_id: str
    status: str
    message: str
    report_id: Optional[str] = None


class ReportResponse(BaseModel):
    report_id: str
    batch_id: str
    vendor_id: str
    status: str
    critical_count: int
    warning_count: int
    summary: str
    generated_at: datetime
