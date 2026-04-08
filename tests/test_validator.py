import pytest
from app.services.validator import ValidationEngine
from app.utils.demo_data import create_demo_contract
from app.models.schemas import Severity


def test_validator_clean_data():
    contract = create_demo_contract()
    validator = ValidationEngine(contract)
    
    clean_records = [
        {
            "member_id": "M123456",
            "claim_id": "CLM001",
            "provider_npi": "1234567890",
            "diagnosis_code": "E11.9",
            "procedure_code": "99213",
            "claim_amount": 150.00,
            "place_of_service": "11"
        }
    ]
    
    findings = validator.validate_batch(clean_records)
    
    critical_findings = [f for f in findings if f.severity == Severity.CRITICAL]
    assert len(critical_findings) == 0


def test_validator_missing_required_field():
    contract = create_demo_contract()
    validator = ValidationEngine(contract)
    
    bad_records = [
        {
            "member_id": "M123456",
            "claim_id": "CLM001",
            "diagnosis_code": "E11.9",
            "procedure_code": "99213",
            "claim_amount": 150.00,
            "place_of_service": "11"
        }
    ]
    
    findings = validator.validate_batch(bad_records)
    
    critical_findings = [f for f in findings if f.severity == Severity.CRITICAL]
    assert len(critical_findings) > 0
    assert any("provider_npi" in f.message for f in critical_findings)


def test_validator_invalid_pattern():
    contract = create_demo_contract()
    validator = ValidationEngine(contract)
    
    bad_records = [
        {
            "member_id": "INVALID",
            "claim_id": "CLM001",
            "provider_npi": "1234567890",
            "diagnosis_code": "E11.9",
            "procedure_code": "99213",
            "claim_amount": 150.00,
            "place_of_service": "11"
        }
    ]
    
    findings = validator.validate_batch(bad_records)
    
    pattern_findings = [f for f in findings if "pattern" in f.message.lower()]
    assert len(pattern_findings) > 0


def test_validator_duplicate_records():
    contract = create_demo_contract()
    validator = ValidationEngine(contract)
    
    duplicate_records = [
        {
            "member_id": "M123456",
            "claim_id": "CLM001",
            "provider_npi": "1234567890",
            "diagnosis_code": "E11.9",
            "procedure_code": "99213",
            "claim_amount": 150.00,
            "place_of_service": "11"
        },
        {
            "member_id": "M123456",
            "claim_id": "CLM001",
            "provider_npi": "1234567890",
            "diagnosis_code": "E11.9",
            "procedure_code": "99213",
            "claim_amount": 150.00,
            "place_of_service": "11"
        }
    ]
    
    findings = validator.validate_batch(duplicate_records)
    
    duplicate_findings = [f for f in findings if "duplicate" in f.message.lower()]
    assert len(duplicate_findings) > 0
