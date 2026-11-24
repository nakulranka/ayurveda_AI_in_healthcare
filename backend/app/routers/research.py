"""
Research router for AyurVidya.

Routes
------
GET /api/v1/research/metrics        – latest retrieval evaluation metrics
GET /api/v1/research/pipeline-info  – describe the retrieval pipeline
"""
from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status

from backend.app.schemas.retrieval import ResearchMetrics
from backend.app.dependencies import get_db_session

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/research", tags=["Research"])

# ---------------------------------------------------------------------------
# Pipeline description (static metadata)
# ---------------------------------------------------------------------------
_PIPELINE_INFO: Dict[str, Any] = {
    "name": "AyurVidya Hybrid RAG Pipeline",
    "version": "1.0.0",
    "stages": [
        {
            "order": 1,
            "name": "NLP Extraction",
            "description": (
                "Tokenise and normalise free-text symptoms using a fine-tuned "
                "NER model.  Negation detection and severity tagging are applied."
            ),
            "component": "NLPService",
        },
        {
            "order": 2,
            "name": "Safety Pre-Check",
            "description": (
                "Red-flag keyword scan.  If an emergency keyword is detected the "
                "pipeline short-circuits and returns a safety alert."
            ),
            "component": "RedFlagFilter",
        },
        {
            "order": 3,
            "name": "Hybrid Retrieval",
            "description": (
                "BM25 (keyword) and FAISS (dense) retrieval results are merged "
                "via Reciprocal Rank Fusion (RRF) to produce a ranked candidate set."
            ),
            "component": "RetrievalService",
            "sub_components": ["BM25Retriever", "FAISSRetriever", "RRFFusion"],
        },
        {
            "order": 4,
            "name": "RAG Augmentation",
            "description": (
                "A large language model generates a contextual explanation for each "
                "retrieved record, grounded strictly in the source texts."
            ),
            "component": "RAGService",
        },
        {
            "order": 5,
            "name": "Quantity Validation",
            "description": (
                "Post-generation check that every quantity claim in the RAG "
                "explanation matches a cited source; conflicts are flagged."
            ),
            "component": "QuantityValidator",
        },
    ],
    "embeddingModel": "all-MiniLM-L6-v2",
    "bm25Backend": "rank-bm25",
    "vectorStore": "FAISS (IndexFlatIP)",
    "llmBackend": "google-generativeai (gemini-pro)",
    "fusionStrategy": "Reciprocal Rank Fusion (k=60)",
}


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get(
    "/metrics",
    response_model=ResearchMetrics,
    summary="Latest retrieval evaluation metrics",
)
async def get_research_metrics(
    db=Depends(get_db_session),
) -> ResearchMetrics:
    """
    Return the most recent evaluation metrics stored in the ``EvaluationRecord``
    table.

    Metrics include:
    - **Precision@k** – fraction of retrieved records that are relevant.
    - **Recall@k** – fraction of relevant records that are retrieved.
    - **MRR** – Mean Reciprocal Rank of the first relevant result.
    - **Source attribution accuracy** – citations correctly matched to claims.
    - **Quantity fidelity** – quantity values grounded in cited sources.
    - **Unsupported claim rate** – LLM claims without source backing.
    """
    try:
        # Lazy import to avoid circular dependencies.
        from backend.app.services.evaluation_service import EvaluationService  # type: ignore

        svc = EvaluationService(db)
        latest = await svc.get_latest_metrics()
        return latest
    except ImportError:
        # EvaluationService not yet implemented – return empty metrics.
        logger.debug("EvaluationService not found; returning empty metrics.")
        return ResearchMetrics(hasData=False)
    except Exception as exc:
        logger.error("get_research_metrics failed: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to fetch evaluation metrics at this time.",
        ) from exc


@router.get(
    "/pipeline-info",
    response_model=Dict[str, Any],
    summary="Describe the retrieval pipeline architecture",
)
async def get_pipeline_info() -> Dict[str, Any]:
    """
    Return static metadata describing the AyurVidya retrieval pipeline stages,
    components, models, and fusion strategy.
    """
    return _PIPELINE_INFO
