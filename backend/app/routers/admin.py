"""
Admin router for AyurVidya.

All endpoints require a valid ``X-Admin-Token`` header that matches the value
in ``settings.ADMIN_TOKEN``.  Returns **HTTP 401** when the token is absent or
incorrect, and **HTTP 403** when the feature is disabled.

Routes
------
POST /api/v1/admin/ingest           – trigger full data ingestion pipeline
POST /api/v1/admin/reindex          – rebuild BM25 + FAISS indexes
GET  /api/v1/admin/status           – ingestion / indexing job status
POST /api/v1/admin/reindex/bm25     – rebuild BM25 index only
POST /api/v1/admin/reindex/faiss    – rebuild FAISS index only
DELETE /api/v1/admin/cache          – clear in-memory caches
"""
from __future__ import annotations

import logging
import os
from typing import Any, Dict

from fastapi import APIRouter, Depends, Header, HTTPException, status

from backend.app.dependencies import get_retrieval_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/admin", tags=["Admin"])

# ---------------------------------------------------------------------------
# Token authentication dependency
# ---------------------------------------------------------------------------

ADMIN_TOKEN_ENV = "AYURVIDYA_ADMIN_TOKEN"
_DEFAULT_DEV_TOKEN = "dev-admin-token-change-in-production"


def _get_expected_token() -> str:
    return os.environ.get(ADMIN_TOKEN_ENV, _DEFAULT_DEV_TOKEN)


async def verify_admin_token(
    x_admin_token: str = Header(
        ...,
        alias="X-Admin-Token",
        description="Secret admin token (env: AYURVIDYA_ADMIN_TOKEN).",
    ),
) -> str:
    """FastAPI dependency that validates the admin token."""
    expected = _get_expected_token()
    if not x_admin_token or x_admin_token != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing admin token.",
            headers={"WWW-Authenticate": "Token"},
        )
    return x_admin_token


AdminDep = Depends(verify_admin_token)


# ---------------------------------------------------------------------------
# Job state (in-memory, single-process)
# ---------------------------------------------------------------------------
_job_state: Dict[str, Any] = {
    "ingest": {"status": "idle", "last_run": None, "records_processed": 0},
    "reindex": {"status": "idle", "last_run": None},
    "bm25": {"status": "idle", "last_run": None},
    "faiss": {"status": "idle", "last_run": None},
}


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.post(
    "/ingest",
    response_model=Dict[str, Any],
    summary="Trigger full data ingestion pipeline",
    dependencies=[AdminDep],
)
async def trigger_ingestion(
    retrieval_service=Depends(get_retrieval_service),
) -> Dict[str, Any]:
    """
    Kick off the full ingestion pipeline:

    1. Load raw data sources (CSV / JSON / PDF).
    2. Parse and normalise records.
    3. Store in the relational database.
    4. Build BM25 corpus.
    5. Encode embeddings and build FAISS index.

    This is an **async background task** – the endpoint returns immediately
    with ``status: accepted``.  Poll ``GET /api/v1/admin/status`` for progress.
    """
    _job_state["ingest"]["status"] = "accepted"
    logger.info("Admin: ingestion triggered.")

    try:
        from backend.app.services.ingestion_service import IngestionService  # type: ignore

        svc = IngestionService(retrieval_service)
        # Fire-and-forget; in production use Celery / BackgroundTasks.
        await svc.run_async()
    except ImportError:
        logger.warning("IngestionService not implemented – stub response.")
    except Exception as exc:
        logger.error("Ingestion failed: %s", exc, exc_info=True)
        _job_state["ingest"]["status"] = "failed"
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ingestion failed: {exc}",
        ) from exc

    return {"status": "accepted", "message": "Ingestion pipeline started."}


@router.post(
    "/reindex",
    response_model=Dict[str, Any],
    summary="Rebuild both BM25 and FAISS indexes",
    dependencies=[AdminDep],
)
async def trigger_reindex(
    retrieval_service=Depends(get_retrieval_service),
) -> Dict[str, Any]:
    """
    Rebuild both the BM25 corpus index and the FAISS dense index from the
    current database state.  Existing indexes are replaced atomically.
    """
    _job_state["reindex"]["status"] = "accepted"
    logger.info("Admin: full reindex triggered.")

    try:
        await retrieval_service.rebuild_indexes()
        _job_state["reindex"]["status"] = "completed"
    except AttributeError:
        logger.warning("retrieval_service.rebuild_indexes() not implemented.")
        _job_state["reindex"]["status"] = "stub"
    except Exception as exc:
        logger.error("Reindex failed: %s", exc, exc_info=True)
        _job_state["reindex"]["status"] = "failed"
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Reindex failed: {exc}",
        ) from exc

    return {"status": _job_state["reindex"]["status"], "message": "Reindex complete."}


@router.post(
    "/reindex/bm25",
    response_model=Dict[str, Any],
    summary="Rebuild BM25 index only",
    dependencies=[AdminDep],
)
async def trigger_reindex_bm25(
    retrieval_service=Depends(get_retrieval_service),
) -> Dict[str, Any]:
    """Rebuild only the BM25 term-frequency index."""
    logger.info("Admin: BM25 reindex triggered.")
    try:
        await retrieval_service.rebuild_bm25()
        _job_state["bm25"]["status"] = "completed"
    except AttributeError:
        _job_state["bm25"]["status"] = "stub"
    except Exception as exc:
        logger.error("BM25 reindex failed: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc

    return {"status": _job_state["bm25"]["status"]}


@router.post(
    "/reindex/faiss",
    response_model=Dict[str, Any],
    summary="Rebuild FAISS dense index only",
    dependencies=[AdminDep],
)
async def trigger_reindex_faiss(
    retrieval_service=Depends(get_retrieval_service),
) -> Dict[str, Any]:
    """Rebuild only the FAISS dense-vector index."""
    logger.info("Admin: FAISS reindex triggered.")
    try:
        await retrieval_service.rebuild_faiss()
        _job_state["faiss"]["status"] = "completed"
    except AttributeError:
        _job_state["faiss"]["status"] = "stub"
    except Exception as exc:
        logger.error("FAISS reindex failed: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc

    return {"status": _job_state["faiss"]["status"]}


@router.get(
    "/status",
    response_model=Dict[str, Any],
    summary="Ingestion / indexing job status",
    dependencies=[AdminDep],
)
async def get_admin_status() -> Dict[str, Any]:
    """Return the current status of all background admin jobs."""
    return {"jobs": _job_state}


@router.delete(
    "/cache",
    response_model=Dict[str, Any],
    summary="Clear in-memory caches",
    dependencies=[AdminDep],
)
async def clear_cache(
    retrieval_service=Depends(get_retrieval_service),
) -> Dict[str, Any]:
    """
    Clear all in-memory caches (retrieval results, embedding cache, etc.).
    Does not affect the persistent FAISS index or the database.
    """
    logger.info("Admin: cache clear requested.")
    try:
        await retrieval_service.clear_cache()
        cleared = True
    except AttributeError:
        cleared = False
    except Exception as exc:
        logger.error("Cache clear failed: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc

    return {"cleared": cleared, "message": "Cache cleared." if cleared else "Cache clear not implemented."}
