import pytest
import os
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app
from app.utils.demo_data import create_demo_contract, create_clean_batch
from app.config import settings

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_directories():
    os.makedirs(settings.storage_path, exist_ok=True)
    os.makedirs(settings.contracts_path, exist_ok=True)
    os.makedirs(settings.reports_path, exist_ok=True)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "Healthcare Vendor Onboarding QA API"
    assert data["status"] == "running"


def test_register_contract():
    contract = create_demo_contract()
    response = client.post("/contracts", json=contract.model_dump(mode='json'))
    assert response.status_code == 201
    data = response.json()
    assert data["vendor_id"] == "acme_health"
    assert data["feed_type"] == "claims"


def test_list_contracts():
    response = client.get("/contracts")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_submit_batch():
    contract = create_demo_contract()
    client.post("/contracts", json=contract.model_dump(mode='json'))
    
    batch = create_clean_batch()
    response = client.post("/batches", json=batch.model_dump(mode='json'))
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["batch_id"] == "batch_clean_001"


def test_get_report():
    contract = create_demo_contract()
    client.post("/contracts", json=contract.model_dump(mode='json'))
    
    batch = create_clean_batch()
    batch.batch_id = "test_batch_001"
    client.post("/batches", json=batch.model_dump(mode='json'))
    
    response = client.get(f"/reports/{batch.batch_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["batch_id"] == "test_batch_001"
    assert "status" in data


def test_list_reports():
    response = client.get("/reports")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
