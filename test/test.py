import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_ingest_and_get_leads():
    payload = {
        "source": "test",
        "payload": [
            {"first_name": "Anna", "last_name": "Muller", "birth_place": "Munich, Germany", "last_known_address": "Somewhere 1"}
        ]
    }
    r = client.post('/ingest', json=payload)
    assert r.status_code == 200
    data = r.json()
    assert 'raw_id' in data
    # fetch leads
    r2 = client.get('/leads')
    assert r2.status_code == 200
    leads = r2.json()
    assert isinstance(leads, list)