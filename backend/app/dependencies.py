"""
FastAPI dependency providers for AyurVidya.
"""
from __future__ import annotations

from typing import Generator
from sqlalchemy.orm import Session

from backend.app.database import get_session_factory
from backend.app.services.bm25_service import BM25Service
from backend.app.services.embedding_service import EmbeddingService
from backend.app.services.faiss_service import FAISSService
from backend.app.services.llm_service import LLMService
from backend.app.services.nlp_service import NLPService
from backend.app.services.quantity_service import QuantityService
from backend.app.services.rag_service import RAGService
from backend.app.services.retrieval_service import RetrievalService
from backend.app.services.safety_service import SafetyService

# Singletons for reuse across requests
_nlp_service = None
_safety_service = None
_retrieval_service = None
_rag_service = None
_llm_service = None
_quantity_service = None

def get_db_session() -> Generator[Session, None, None]:
    SessionFactory = get_session_factory()
    db = SessionFactory()
    try:
        yield db
    finally:
        db.close()

def get_db():
    return get_db_session()

def get_nlp_service() -> NLPService:
    global _nlp_service
    if _nlp_service is None:
        _nlp_service = NLPService()
    return _nlp_service

def get_safety_service() -> SafetyService:
    global _safety_service
    if _safety_service is None:
        _safety_service = SafetyService()
    return _safety_service

def get_quantity_service() -> QuantityService:
    global _quantity_service
    if _quantity_service is None:
        _quantity_service = QuantityService()
    return _quantity_service

def get_retrieval_service() -> RetrievalService:
    global _retrieval_service
    if _retrieval_service is None:
        _retrieval_service = RetrievalService()
    return _retrieval_service

def get_llm_service() -> LLMService:
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service

def get_rag_service() -> RAGService:
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService(llm_service=get_llm_service())
    return _rag_service
