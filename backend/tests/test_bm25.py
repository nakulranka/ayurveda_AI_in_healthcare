"""
Unit tests for BM25Service keyword search.
"""
from backend.app.services.bm25_service import BM25Service

def test_bm25_search_relevant_query(bm25_service: BM25Service):
    results = bm25_service.search("dry cough and sore throat", k=5)
    assert len(results) > 0
    top_record, score = results[0]
    assert score > 0
    common_name = top_record.get("commonName") or top_record.get("common_name")
    assert common_name is not None

def test_bm25_search_empty_query(bm25_service: BM25Service):
    results = bm25_service.search("", k=5)
    assert results == []

def test_bm25_search_unknown_token(bm25_service: BM25Service):
    results = bm25_service.search("xyzzyquuxnonexistenttoken", k=5)
    assert results == []
