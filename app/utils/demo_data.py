from datetime import datetime
from app.models.schemas import (
    VendorContract,
    FieldDefinition,
    BusinessRule,
    BatchSubmission,
    FieldType,
    Severity,
)


def create_demo_contract() -> VendorContract:
    return VendorContract(
        vendor_id="acme_health",
        vendor_name="ACME Health Systems",
        feed_type="claims",
        version="1.0",
        fields=[
            FieldDefinition(
                name="member_id",
                field_type=FieldType.STRING,
                required=True,
                pattern=r"^M\d{6}$",
                description="Member identifier"
            ),
            FieldDefinition(
                name="claim_id",
                field_type=FieldType.STRING,
                required=True,
                pattern=r"^CLM\d{3,}$",
                description="Unique claim identifier"
            ),
            FieldDefinition(
                name="provider_npi",
                field_type=FieldType.STRING,
                required=True,
                pattern=r"^\d{10}$",
                description="Provider NPI number"
            ),
            FieldDefinition(
                name="diagnosis_code",
                field_type=FieldType.STRING,
                required=True,
                description="ICD-10 diagnosis code"
            ),
            FieldDefinition(
                name="procedure_code",
                field_type=FieldType.STRING,
                required=True,
                description="CPT procedure code"
            ),
            FieldDefinition(
                name="claim_amount",
                field_type=FieldType.FLOAT,
                required=True,
                min_value=0.0,
                max_value=100000.0,
                description="Claim amount in USD"
            ),
            FieldDefinition(
                name="admit_date",
                field_type=FieldType.DATE,
                required=False,
                description="Admission date"
            ),
            FieldDefinition(
                name="discharge_date",
                field_type=FieldType.DATE,
                required=False,
                description="Discharge date"
            ),
            FieldDefinition(
                name="place_of_service",
                field_type=FieldType.STRING,
                required=True,
                allowed_values=["11", "21", "22", "23", "31", "81"],
                description="Place of service code"
            ),
        ],
        business_rules=[
            BusinessRule(
                rule_id="DATE_SEQUENCE",
                description="Admit date must be before or equal to discharge date",
                rule_type="cross_field",
                severity=Severity.CRITICAL,
                fields=["admit_date", "discharge_date"]
            ),
        ],
        primary_keys=["claim_id"]
    )


def create_clean_batch() -> BatchSubmission:
    return BatchSubmission(
        vendor_id="acme_health",
        batch_id="batch_clean_001",
        feed_type="claims",
        records=[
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
            },
            {
                "member_id": "M123458",
                "claim_id": "CLM003",
                "provider_npi": "1234567892",
                "diagnosis_code": "J44.0",
                "procedure_code": "99215",
                "claim_amount": 300.00,
                "admit_date": "2024-01-17",
                "discharge_date": "2024-01-18",
                "place_of_service": "21"
            },
            {
                "member_id": "M123459",
                "claim_id": "CLM004",
                "provider_npi": "1234567893",
                "diagnosis_code": "M79.3",
                "procedure_code": "99212",
                "claim_amount": 100.00,
                "place_of_service": "11"
            },
            {
                "member_id": "M123460",
                "claim_id": "CLM005",
                "provider_npi": "1234567894",
                "diagnosis_code": "R51",
                "procedure_code": "99213",
                "claim_amount": 175.00,
                "place_of_service": "11"
            }
        ]
    )


def create_bad_batch() -> BatchSubmission:
    return BatchSubmission(
        vendor_id="acme_health",
        batch_id="batch_bad_001",
        feed_type="claims",
        records=[
            {
                "member_id": "INVALID",
                "claim_id": "CLM101",
                "provider_npi": "123",
                "diagnosis_code": "E11.9",
                "procedure_code": "99213",
                "claim_amount": -50.00,
                "admit_date": "2024-01-20",
                "discharge_date": "2024-01-18",
                "place_of_service": "99"
            },
            {
                "member_id": "M123461",
                "claim_id": "CLM102",
                "provider_npi": None,
                "diagnosis_code": "I10",
                "procedure_code": "99214",
                "claim_amount": 200000.00,
                "place_of_service": "11"
            },
            {
                "member_id": "M123462",
                "claim_id": "CLM103",
                "provider_npi": "1234567895",
                "diagnosis_code": None,
                "procedure_code": "99215",
                "claim_amount": 300.00,
                "place_of_service": "21"
            },
            {
                "member_id": "M123463",
                "claim_id": "CLM103",
                "provider_npi": "1234567896",
                "diagnosis_code": "J44.0",
                "procedure_code": "99212",
                "claim_amount": 100.00,
                "place_of_service": "11"
            },
        ]
    )
