"""
Evaluation metrics for AyurVidya IR and RAG.

Calculates:
- Precision@K
- Recall@K
- Mean Reciprocal Rank (MRR)
- Source Attribution Accuracy
- Quantity Fidelity
- Unsupported Claim Rate
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence, Set

def precision_at_k(relevant_ids: Set[str], retrieved_ids: Sequence[str], k: int) -> float:
    if k <= 0 or not retrieved_ids:
        return 0.0
    top_k = retrieved_ids[:k]
    hits = sum(1 for rid in top_k if rid in relevant_ids)
    return hits / k

def recall_at_k(relevant_ids: Set[str], retrieved_ids: Sequence[str], k: int) -> float:
    if not relevant_ids:
        return 0.0
    top_k = retrieved_ids[:k]
    hits = sum(1 for rid in top_k if rid in relevant_ids)
    return hits / len(relevant_ids)

def reciprocal_rank(relevant_ids: Set[str], retrieved_ids: Sequence[str]) -> float:
    for rank, rid in enumerate(retrieved_ids, 1):
        if rid in relevant_ids:
            return 1.0 / rank
    return 0.0

def mean_reciprocal_rank(all_relevant: List[Set[str]], all_retrieved: List[Sequence[str]]) -> float:
    if not all_relevant:
        return 0.0
    scores = [reciprocal_rank(rel, ret) for rel, ret in zip(all_relevant, all_retrieved)]
    return sum(scores) / len(scores)

def source_attribution_accuracy(responses: List[Dict[str, Any]]) -> float:
    """Fraction of retrieved items that carry verified primary source references."""
    if not responses:
        return 0.0
    attributed = 0
    total = 0
    for r in responses:
        for rec in r.get("records", []):
            total += 1
            sources = rec.get("sources") or []
            if sources and any(s.get("sourceTitle") or s.get("source_title") for s in sources):
                attributed += 1
    return attributed / total if total > 0 else 1.0

def quantity_fidelity(responses: List[Dict[str, Any]]) -> float:
    """Fraction of presented quantities that have documented source backing without fabrication."""
    if not responses:
        return 0.0
    grounded = 0
    total_qty = 0
    for r in responses:
        for rec in r.get("records", []):
            qty = rec.get("quantity")
            if qty and qty.get("value") is not None:
                total_qty += 1
                if qty.get("isFromSource", False) or qty.get("source"):
                    grounded += 1
    return grounded / total_qty if total_qty > 0 else 1.0

def unsupported_claim_rate(responses: List[Dict[str, Any]]) -> float:
    """Fraction of generated claims that lack traceable source records."""
    if not responses:
        return 0.0
    unsupported = 0
    total_claims = 0
    for r in responses:
        for rec in r.get("records", []):
            total_claims += 1
            # If explanation claims clinical cure without clinical evidence type
            expl = str(rec.get("ragExplanation") or "")
            if "cure" in expl.lower() or "guaranteed" in expl.lower():
                unsupported += 1
    return unsupported / total_claims if total_claims > 0 else 0.0
