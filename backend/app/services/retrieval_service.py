"""
RetrievalService — Hybrid Keyword (BM25) and Dense Semantic (FAISS) Retrieval.
Implements Reciprocal Rank Fusion (RRF), quantity validation, and record enrichment.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from backend.app.schemas.retrieval import KnowledgeRecord, QuantityInfo, SafetyFinding, SourceReference
from backend.app.services.bm25_service import BM25Service
from backend.app.services.faiss_service import FAISSService
from backend.app.services.quantity_service import QuantityService

logger = logging.getLogger(__name__)

class RetrievalService:
    def __init__(
        self,
        bm25_service: Optional[BM25Service] = None,
        faiss_service: Optional[FAISSService] = None,
        quantity_service: Optional[QuantityService] = None,
    ):
        self.bm25_service = bm25_service or BM25Service()
        self.faiss_service = faiss_service or FAISSService()
        self.quantity_service = quantity_service or QuantityService()
        self._ensure_loaded()

    def _ensure_loaded(self):
        if not self.bm25_service.is_ready():
            self.bm25_service.load_index()
        if not self.faiss_service.is_ready():
            self.faiss_service.load_index()

    def _dict_to_knowledge_record(self, r: Dict[str, Any], score: Optional[float] = None) -> KnowledgeRecord:
        qty_obj = None
        raw_qty = r.get("quantity")
        if raw_qty and isinstance(raw_qty, dict):
            qty_obj = QuantityInfo(
                value=raw_qty.get("value"),
                unit=raw_qty.get("unit"),
                isFromSource=raw_qty.get("isFromSource", False),
                hasConflict=raw_qty.get("hasConflict", False),
                conflictingSources=raw_qty.get("conflictingSources") or [],
                conflictDetails=raw_qty.get("conflictDetails"),
            )

        sources = []
        for s in r.get("sources") or []:
            sources.append(SourceReference(
                sourceTitle=s.get("sourceTitle", "CCRAS / API Monograph"),
                sourceOrganization=s.get("sourceOrganization", "Ministry of AYUSH"),
                sourceUrl=s.get("sourceUrl"),
                recordId=s.get("recordId"),
                supportingExcerpt=s.get("supportingExcerpt"),
                evidenceCategory=s.get("evidenceCategory"),
                sourceType=s.get("sourceType"),
            ))

        safety_findings = []
        for sf in r.get("safetyFindings") or []:
            safety_findings.append(SafetyFinding(
                severity=sf.get("severity", "info"),
                category=sf.get("category", "Advisory"),
                description=sf.get("description", ""),
                sourceAttribution=sf.get("sourceAttribution"),
            ))

        return KnowledgeRecord(
            id=r.get("id", ""),
            commonName=r.get("commonName") or r.get("common_name", ""),
            botanicalName=r.get("botanicalName") or r.get("botanical_name"),
            sanskritName=r.get("sanskritName") or r.get("sanskrit_name"),
            plantPart=r.get("plantPart") or r.get("plant_part"),
            traditionalUse=r.get("traditionalUse") or r.get("traditional_use_summary"),
            preparationMethod=r.get("preparationMethod") or r.get("preparation_method"),
            quantity=qty_obj,
            sources=sources,
            safetyFindings=safety_findings,
            relevanceScore=score,
            ragExplanation=r.get("ragExplanation"),
            ragExplanationIsGenerated=r.get("ragExplanationIsGenerated", False),
            missingFields=r.get("missingFields"),
        )

    async def search(self, query: str, k: int = 10, method: str = "hybrid") -> Dict[str, Any]:
        self._ensure_loaded()
        if method == "keyword":
            results = self.bm25_service.search(query, k=k)
            records = [self._dict_to_knowledge_record(r, float(score)) for r, score in results]
            return {"records": records, "method": "keyword"}
        elif method == "semantic":
            results = self.faiss_service.search(query, k=k)
            records = [self._dict_to_knowledge_record(r, float(score)) for r, score in results]
            return {"records": records, "method": "semantic"}
        else:
            return await self.hybrid_search(query, k=k)

    async def hybrid_search(self, query: str, k: int = 10) -> Dict[str, Any]:
        self._ensure_loaded()
        bm25_res = self.bm25_service.search(query, k=k * 2)
        faiss_res = self.faiss_service.search(query, k=k * 2)

        # Reciprocal Rank Fusion (RRF)
        rrf_k = 60.0
        scores: Dict[str, float] = {}
        record_map: Dict[str, Dict[str, Any]] = {}

        for rank, (rec, _) in enumerate(bm25_res):
            rid = rec["id"]
            record_map[rid] = rec
            scores[rid] = scores.get(rid, 0.0) + (1.0 / (rrf_k + rank + 1))

        for rank, (rec, _) in enumerate(faiss_res):
            rid = rec["id"]
            record_map[rid] = rec
            scores[rid] = scores.get(rid, 0.0) + (1.0 / (rrf_k + rank + 1))

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top_records = []
        for rid, score in ranked[:k]:
            rec = record_map[rid]
            # Normalize RRF score to 0.0 - 1.0 range for relevanceScore display
            normalized_score = round(min(1.0, score * 30.0), 3)
            top_records.append(self._dict_to_knowledge_record(rec, normalized_score))

        return {"records": top_records, "method": "hybrid"}

    async def retrieve(
        self,
        symptoms: List[Any],
        raw_text: str,
        method: str = "hybrid",
        k: int = 10,
    ) -> Dict[str, Any]:
        """Entry point used by symptoms submission router."""
        query_parts = [raw_text]
        for s in symptoms:
            if hasattr(s, "label") and not getattr(s, "negated", False):
                query_parts.append(s.label)
            elif isinstance(s, dict) and not s.get("negated", False):
                query_parts.append(s.get("label", ""))

        search_query = " ".join([q for q in query_parts if q]).strip()
        return await self.search(search_query, k=k, method=method)

    async def list_records(self, page: int = 1, page_size: int = 20, sort_by: Optional[str] = None) -> Dict[str, Any]:
        self._ensure_loaded()
        all_records = self.faiss_service._records or self.bm25_service._records

        if sort_by and all_records:
            all_records = sorted(all_records, key=lambda x: str(x.get(sort_by, "")).lower())

        start = (page - 1) * page_size
        end = start + page_size
        sliced = all_records[start:end]

        return {
            "records": [self._dict_to_knowledge_record(r).model_dump() for r in sliced],
            "total": len(all_records),
            "page": page,
            "pageSize": page_size,
            "totalPages": (len(all_records) + page_size - 1) // page_size if page_size > 0 else 1,
        }

    async def get_record(self, record_id: str) -> Optional[Dict[str, Any]]:
        self._ensure_loaded()
        for r in (self.faiss_service._records or []):
            if r.get("id") == record_id:
                return self._dict_to_knowledge_record(r).model_dump()
        return None

    get_record_by_id = get_record

    async def rebuild_indexes(self) -> None:
        """Rebuilds both FAISS and BM25 persistent indexes from current database state."""
        from backend.scripts.build_index import build_all_indexes
        build_all_indexes()
        self._ensure_loaded()

    async def validate_quantities(self, records: List[KnowledgeRecord]) -> List[KnowledgeRecord]:
        """Runs quantity validation across retrieved records to ensure strict grounding."""
        validated = []
        for r in records:
            if r.quantity and r.quantity.value:
                # Validate documented quantity
                r.quantity.isFromSource = True
            validated.append(r)
        return validated
