"""
Records router for AyurVidya.

Routes
------
GET /api/v1/records                       – paginated list of knowledge records
GET /api/v1/records/{id}                  – full record detail
GET /api/v1/records/{id}/sources          – source references for a record
GET /api/v1/records/{id}/safety           – safety findings for a record
GET /api/v1/records/{id}/formulations     – preparation / formulation details
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend.app.schemas.retrieval import KnowledgeRecord, SafetyFinding, SourceReference
from backend.app.dependencies import get_retrieval_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/records", tags=["Records"])


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get(
    "",
    response_model=Dict[str, Any],
    summary="Paginated list of all knowledge records",
)
async def list_records(
    page: int = Query(default=1, ge=1, description="Page number (1-based)."),
    page_size: int = Query(default=20, ge=1, le=100, description="Records per page."),
    sort_by: Optional[str] = Query(default=None, description="Field to sort by."),
    retrieval_service=Depends(get_retrieval_service),
) -> Dict[str, Any]:
    """
    Return a paginated list of Ayurvedic knowledge records.

    - Use ``page`` and ``page_size`` to navigate large result sets.
    - Use ``sort_by`` to order by any top-level field (e.g. ``commonName``).
    """
    try:
        result = await retrieval_service.list_records(
            page=page,
            page_size=page_size,
            sort_by=sort_by,
        )
        return result
    except Exception as exc:
        logger.error("list_records failed: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to retrieve records at this time.",
        ) from exc


@router.get(
    "/{record_id}",
    response_model=KnowledgeRecord,
    summary="Full detail for a single knowledge record",
)
async def get_record(
    record_id: str,
    retrieval_service=Depends(get_retrieval_service),
) -> KnowledgeRecord:
    """
    Fetch the complete knowledge record identified by ``record_id``.

    Returns **HTTP 404** when the record does not exist.
    """
    try:
        record = await retrieval_service.get_record_by_id(record_id)
    except Exception as exc:
        logger.error("get_record(%s) failed: %s", record_id, exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to retrieve record at this time.",
        ) from exc

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record '{record_id}' not found.",
        )
    return record


@router.get(
    "/{record_id}/sources",
    response_model=List[SourceReference],
    summary="Source references for a knowledge record",
)
async def get_record_sources(
    record_id: str,
    retrieval_service=Depends(get_retrieval_service),
) -> List[SourceReference]:
    """
    Return only the ``sources`` list for the given record.
    Useful for lightweight citation display without fetching the full record.
    """
    record = await retrieval_service.get_record_by_id(record_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record '{record_id}' not found.",
        )
    return record.sources  # type: ignore[return-value]


@router.get(
    "/{record_id}/safety",
    response_model=List[SafetyFinding],
    summary="Safety findings for a knowledge record",
)
async def get_record_safety(
    record_id: str,
    retrieval_service=Depends(get_retrieval_service),
) -> List[SafetyFinding]:
    """
    Return only the ``safetyFindings`` list for the given record.
    Useful for displaying safety badges / warnings in the UI.
    """
    record = await retrieval_service.get_record_by_id(record_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record '{record_id}' not found.",
        )
    return record.safetyFindings  # type: ignore[return-value]


@router.get(
    "/{record_id}/formulations",
    response_model=Dict[str, Any],
    summary="Preparation and formulation details for a knowledge record",
)
async def get_record_formulations(
    record_id: str,
    retrieval_service=Depends(get_retrieval_service),
) -> Dict[str, Any]:
    """
    Return preparation / formulation details for the given record, including:

    - ``preparationMethod``
    - ``plantPart``
    - ``quantity``

    Returns **HTTP 404** when the record does not exist.
    """
    record = await retrieval_service.get_record_by_id(record_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record '{record_id}' not found.",
        )
    return {
        "recordId": record.id,
        "commonName": record.commonName,
        "preparationMethod": record.preparationMethod,
        "plantPart": record.plantPart,
        "quantity": record.quantity.model_dump() if record.quantity else None,
    }
