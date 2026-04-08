import pytest
from app.services.profiler import BatchProfiler


def test_profiler_basic():
    records = [
        {
            "member_id": "M123456",
            "claim_amount": 150.00,
            "place_of_service": "11"
        },
        {
            "member_id": "M123457",
            "claim_amount": 200.00,
            "place_of_service": "11"
        },
        {
            "member_id": "M123458",
            "claim_amount": 300.00,
            "place_of_service": "21"
        }
    ]
    
    profiler = BatchProfiler()
    profile = profiler.profile_batch(records)
    
    assert profile.row_count == 3
    assert profile.column_count == 3
    assert "member_id" in profile.completeness
    assert profile.completeness["member_id"] == 100.0


def test_profiler_null_handling():
    records = [
        {
            "member_id": "M123456",
            "claim_amount": 150.00,
            "place_of_service": "11"
        },
        {
            "member_id": "M123457",
            "claim_amount": None,
            "place_of_service": "11"
        }
    ]
    
    profiler = BatchProfiler()
    profile = profiler.profile_batch(records)
    
    assert profile.null_rates["claim_amount"] == 50.0
    assert profile.completeness["claim_amount"] == 50.0


def test_profiler_numeric_stats():
    records = [
        {"amount": 100.0},
        {"amount": 200.0},
        {"amount": 300.0}
    ]
    
    profiler = BatchProfiler()
    profile = profiler.profile_batch(records)
    
    assert "amount" in profile.numeric_stats
    assert profile.numeric_stats["amount"]["min"] == 100.0
    assert profile.numeric_stats["amount"]["max"] == 300.0
    assert profile.numeric_stats["amount"]["mean"] == 200.0
