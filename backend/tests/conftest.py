"""
Pytest configuration and shared fixtures for AyurVidya test suite.
"""
from __future__ import annotations

import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from backend.app.main import app
from backend.app.services.bm25_service import BM25Service
from backend.app.services.faiss_service import FAISSService
from backend.app.services.nlp_service import NLPService
from backend.app.services.quantity_service import QuantityService
from backend.app.services.safety_service import SafetyService

@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
def nlp_service():
    return NLPService()

@pytest.fixture
def safety_service():
    return SafetyService()

@pytest.fixture
def quantity_service():
    return QuantityService()

@pytest.fixture
def bm25_service():
    svc = BM25Service()
    svc.load_index()
    return svc

@pytest.fixture
def faiss_service():
    svc = FAISSService()
    svc.load_index()
    return svc
