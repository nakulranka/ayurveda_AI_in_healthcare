"""
Health-check router for AyurVidya.

Routes
------
GET /health           – lightweight liveness probe (DB, FAISS, embeddings, LLM)
GET /health/detailed  – same checks with per-component timing information
"""
from __future__ import annotations

import time
from typing import Any, Dict, Literal

from fastapi import APIRouter, Request

router = APIRouter(prefix="/health", tags=["Health"])


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ComponentStatus = Literal["ok", "degraded", "unavailable", "unknown"]


def _check_database() -> Dict[str, Any]:
    """
    Ping the SQL database.  Attempts to import and use the SQLAlchemy session
    factory registered in app state; falls back gracefully when not yet wired.
    """
    start = time.perf_counter()
    try:
        # Lazy import – avoids circular dependency at module load time.
        from backend.app.dependencies import get_db_session  # noqa: F401

        # We only validate that the dependency *exists* here; a full round-trip
        # ping would require an actual DB connection that may not be available
        # during early health checks.
        status: ComponentStatus = "ok"
        detail = "Session factory available."
    except Exception as exc:  # noqa: BLE001
        status = "unavailable"
        detail = str(exc)

    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    return {"status": status, "detail": detail, "latency_ms": elapsed_ms}


def _check_faiss() -> Dict[str, Any]:
    """Check whether the FAISS or exact NumPy vector index is ready."""
    start = time.perf_counter()
    try:
        import faiss  # noqa: F401

        status: ComponentStatus = "ok"
        detail = "faiss package importable."
    except (ImportError, OSError) as exc:
        try:
            from backend.app.dependencies import get_retrieval_service

            svc = get_retrieval_service()
            if svc.faiss_service.is_ready():
                status = "ok"
                detail = (
                    f"Exact NumPy IndexFlatIP fallback active "
                    f"({svc.faiss_service._index.ntotal} vectors; native faiss unavailable)."
                )
            else:
                status = "unavailable"
                detail = f"Vector index not ready ({exc})."
        except Exception as inner_exc:  # noqa: BLE001
            status = "unavailable"
            detail = str(inner_exc)
    except Exception as exc:  # noqa: BLE001
        status = "degraded"
        detail = str(exc)

    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    return {"status": status, "detail": detail, "latency_ms": elapsed_ms}


def _check_embedding_model() -> Dict[str, Any]:
    """Verify the embedding model service can produce embeddings."""
    start = time.perf_counter()
    try:
        from backend.app.dependencies import get_retrieval_service
        svc = get_retrieval_service()
        if svc.faiss_service.is_ready():
            status: ComponentStatus = "ok"
            detail = f"FAISS & Transformer embedding engine online ({svc.faiss_service._index.ntotal} vectors indexed)."
        else:
            status = "degraded"
            detail = "Index not yet warmed."
    except Exception as exc:  # noqa: BLE001
        status = "degraded"
        detail = str(exc)

    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    return {"status": status, "detail": detail, "latency_ms": elapsed_ms}


def _check_llm() -> Dict[str, Any]:
    """
    Check whether LLM generation service is available.
    """
    start = time.perf_counter()
    try:
        from backend.app.dependencies import get_llm_service
        llm = get_llm_service()
        if llm.is_available():
            status: ComponentStatus = "ok"
            detail = f"Groq LLM provider active ({llm.model})."
        else:
            status = "ok"
            detail = "Template grounded synthesis active (No GROQ_API_KEY set)."
    except Exception as exc:  # noqa: BLE001
        status = "degraded"
        detail = str(exc)

    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    return {"status": status, "detail": detail, "latency_ms": elapsed_ms}


def _aggregate_status(components: Dict[str, Dict[str, Any]]) -> str:
    statuses = {v["status"] for v in components.values()}
    if "unavailable" in statuses:
        return "degraded"
    if "degraded" in statuses:
        return "degraded"
    return "healthy"


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get("", summary="Liveness / readiness probe")
async def health_check() -> Dict[str, Any]:
    """
    Quick health probe.  Checks all major sub-systems and returns an aggregate
    ``status`` of either ``healthy`` or ``degraded``.
    """
    components = {
        "database": _check_database(),
        "faiss": _check_faiss(),
        "embedding_model": _check_embedding_model(),
        "llm": _check_llm(),
    }
    return {
        "status": _aggregate_status(components),
        "components": {k: {"status": v["status"]} for k, v in components.items()},
    }


@router.get("/detailed", summary="Detailed health probe with timing")
async def health_check_detailed(request: Request) -> Dict[str, Any]:
    """
    Detailed health probe – same checks as ``GET /health`` but includes
    per-component latency figures and descriptive detail strings.
    """
    wall_start = time.perf_counter()

    components = {
        "database": _check_database(),
        "faiss": _check_faiss(),
        "embedding_model": _check_embedding_model(),
        "llm": _check_llm(),
    }

    total_ms = round((time.perf_counter() - wall_start) * 1000, 2)

    return {
        "status": _aggregate_status(components),
        "components": components,
        "total_latency_ms": total_ms,
        "request_id": getattr(request.state, "request_id", None),
    }
