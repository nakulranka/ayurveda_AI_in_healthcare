"""
Integration tests for FastAPI endpoints.
"""
from fastapi.testclient import TestClient

def test_health_endpoint(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] in ("healthy", "ok")
    assert data["components"]["database"]["status"] == "ok"
    assert data["components"]["faiss"]["status"] == "ok"

def test_symptom_suggestions_endpoint(client: TestClient):
    r = client.get("/api/v1/symptoms/suggestions")
    assert r.status_code == 200
    suggestions = r.json()
    assert isinstance(suggestions, list)
    assert len(suggestions) > 0
    assert "Fever" in suggestions or "Cough" in suggestions

def test_symptoms_submit_normal(client: TestClient):
    payload = {"rawText": "I have a dry cough and irritated throat"}
    r = client.post("/api/v1/symptoms/submit", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"
    assert len(data["records"]) > 0
    assert data["records"][0]["commonName"] is not None
    assert data["records"][0]["sources"] is not None

def test_symptoms_submit_red_flag_triggers_safety(client: TestClient):
    payload = {"rawText": "I have crushing chest pain and shortness of breath"}
    r = client.post("/api/v1/symptoms/submit", json=payload)
    assert r.status_code == 200
    data = r.json()
    # Red-flag symptom must yield 0 remedy records and an explicit emergency safety alert
    assert data["records"] == []
    assert data["safetyAlert"] is not None
    assert "emergency" in data["safetyAlert"].lower() or "medical attention" in data["safetyAlert"].lower()

def test_hybrid_search_endpoint(client: TestClient):
    payload = {"query": "indigestion and bloating", "k": 3}
    r = client.post("/api/v1/search/hybrid", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["method"] == "hybrid"
    assert len(data["records"]) > 0

def test_symptoms_submit_syndrome_alert_dengue(client: TestClient):
    payload = {"rawText": "high fever, body pain, red spots on the back"}
    r = client.post("/api/v1/symptoms/submit", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"
    # Clinical syndrome alert must be populated
    assert data["syndromeAlert"] is not None
    assert "Dengue" in data["syndromeAlert"]["conditionName"]
    assert any("platelet" in a.lower() or "cbc" in a.lower() for a in data["syndromeAlert"]["recommendedActions"])
    # Supportive remedies (like Papaya Leaf or Giloy) must be retrieved and annotated
    assert len(data["records"]) > 0
    herb_names = [rec["commonName"].lower() for rec in data["records"]]
    assert any("papaya" in h or "giloy" in h for h in herb_names)

def test_list_records_paginated(client: TestClient):
    r = client.get("/api/v1/records?page=1&page_size=10")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] >= 60
    assert len(data["records"]) == 10

def test_get_individual_record_detail(client: TestClient):
    r_list = client.get("/api/v1/records?page=1&page_size=1")
    first_id = r_list.json()["records"][0]["id"]

    r_detail = client.get(f"/api/v1/records/{first_id}")
    assert r_detail.status_code == 200
    record = r_detail.json()
    assert record["id"] == first_id
    assert "commonName" in record
