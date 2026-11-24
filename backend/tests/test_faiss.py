"""
Unit tests for FAISSService dense semantic retrieval.
"""
from backend.app.services.faiss_service import FAISSService

def test_faiss_search_relevant_query(faiss_service: FAISSService):
    results = faiss_service.search("respiratory throat discomfort", k=5)
    assert len(results) > 0
    top_record, score = results[0]
    # Cosine similarity for normalized vectors is typically between -1 and 1
    assert -1.0 <= score <= 1.0
    common_name = top_record.get("commonName") or top_record.get("common_name")
    assert common_name is not None

def test_faiss_search_empty_query(faiss_service: FAISSService):
    results = faiss_service.search("", k=5)
    assert results == []

def test_faiss_is_ready(faiss_service: FAISSService):
    assert faiss_service.is_ready() is True
    assert faiss_service._index.ntotal >= 60
