"""
Search router for AyurVidya.

Routes
------
POST /api/v1/search/keyword   – BM25 keyword search only
POST /api/v1/search/semantic  – FAISS dense-vector search only
POST /api/v1/search/hybrid    – BM25 + FAISS reciprocal-rank fusion
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, Request, status

from backend.app.schemas.retrieval import KnowledgeRecord, SearchRequest
from backend.app.dependencies import get_retrieval_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/search", tags=["Search"])


# ---------------------------------------------------------------------------
# Shared helper
# ---------------------------------------------------------------------------

async def _run_search(
    method: str,
    payload: SearchRequest,
    retrieval_service,
    request_id: str,
) -> Dict[str, Any]:
    """Dispatch a search to the retrieval service and format the response."""
    try:
        result = await retrieval_service.search(
            query=payload.query,
            k=payload.k,
            method=method,
        )
        records: List[KnowledgeRecord] = result.get("records", [])
        return {
            "query": payload.query,
            "method": method,
            "totalResults": len(records),
            "records": [r.model_dump() if hasattr(r, "model_dump") else r for r in records],
            "requestId": request_id,
        }
    except Exception as exc:
        logger.error("Search [%s] failed [%s]: %s", method, request_id, exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"{method.capitalize()} search temporarily unavailable: {exc}",
        ) from exc


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.post(
    "/keyword",
    summary="BM25 keyword search",
    response_model=Dict[str, Any],
)
async def keyword_search(
    payload: SearchRequest,
    request: Request,
    retrieval_service=Depends(get_retrieval_service),
) -> Dict[str, Any]:
    """
    Pure BM25 term-frequency keyword search.

    - Fast, interpretable, good for exact terminology queries.
    - ``k`` controls the maximum number of results returned.
    """
    request_id: str = getattr(request.state, "request_id", "unknown")
    return await _run_search("keyword", payload, retrieval_service, request_id)


@router.post(
    "/semantic",
    summary="FAISS dense-vector semantic search",
    response_model=Dict[str, Any],
)
async def semantic_search(
    payload: SearchRequest,
    request: Request,
    retrieval_service=Depends(get_retrieval_service),
) -> Dict[str, Any]:
    """
    Dense-vector semantic search using FAISS and sentence-transformer embeddings.

    - Captures meaning even when exact keywords are absent.
    - ``k`` controls the number of nearest-neighbour vectors retrieved.
    """
    request_id: str = getattr(request.state, "request_id", "unknown")
    return await _run_search("semantic", payload, retrieval_service, request_id)


@router.post(
    "/hybrid",
    summary="Hybrid BM25 + FAISS search with RRF fusion",
    response_model=Dict[str, Any],
)
async def hybrid_search(
    payload: SearchRequest,
    request: Request,
    retrieval_service=Depends(get_retrieval_service),
) -> Dict[str, Any]:
    """
    Hybrid search combining BM25 and FAISS results via Reciprocal Rank Fusion (RRF).

    - Best of both worlds: exact keyword matching + semantic similarity.
    - Recommended default for symptom-based retrieval.
    """
    request_id: str = getattr(request.state, "request_id", "unknown")
    return await _run_search("hybrid", payload, retrieval_service, request_id)
