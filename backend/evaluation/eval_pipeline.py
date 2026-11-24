"""
Evaluation Pipeline comparing BM25 keyword search, FAISS dense semantic search,
and Hybrid RRF retrieval against a curated evaluation test set.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from backend.app.services.bm25_service import BM25Service
from backend.app.services.faiss_service import FAISSService
from backend.app.services.retrieval_service import RetrievalService
from backend.evaluation.metrics import (
    mean_reciprocal_rank,
    precision_at_k,
    quantity_fidelity,
    recall_at_k,
    source_attribution_accuracy,
    unsupported_claim_rate,
)

logger = logging.getLogger(__name__)

# Evaluation gold standard queries and expected relevant plants
EVAL_GROUND_TRUTH = [
    {
        "query": "dry cough and throat irritation",
        "expected_botanicals": ["Glycyrrhiza glabra", "Ocimum sanctum", "Justicia adhatoda", "Piper longum"]
    },
    {
        "query": "indigestion bloating and loss of appetite",
        "expected_botanicals": ["Zingiber officinale", "Trachyspermum ammi", "Foeniculum vulgare", "Cuminum cyminum"]
    },
    {
        "query": "joint pain arthritis and swelling",
        "expected_botanicals": ["Boswellia serrata", "Commiphora mukul", "Curcuma longa", "Vitex negundo"]
    },
    {
        "query": "stress anxiety and sleeplessness insomnia",
        "expected_botanicals": ["Withania somnifera", "Bacopa monnieri", "Convolvulus pluricaulis", "Nardostachys jatamansi"]
    },
    {
        "query": "fever body ache and low-grade temperature",
        "expected_botanicals": ["Tinospora cordifolia", "Andrographis paniculata", "Cyperus rotundus", "Ocimum sanctum"]
    },
    {
        "query": "skin rash itching and skin irritation",
        "expected_botanicals": ["Azadirachta indica", "Rubia cordifolia", "Curcuma longa", "Acacia catechu"]
    },
    {
        "query": "constipation and irregular bowel movements",
        "expected_botanicals": ["Terminalia chebula", "Emblica officinalis + Terminalia chebula + Terminalia bellirica", "Ricinus communis"]
    },
    {
        "query": "acid reflux and heartburn",
        "expected_botanicals": ["Glycyrrhiza glabra", "Phyllanthus emblica", "Asparagus racemosus", "Aloe barbadensis (Aloe vera)"]
    },
    {
        "query": "loose stools and acute diarrhea",
        "expected_botanicals": ["Holarrhena antidysenterica", "Aegle marmelos", "Myristica fragrans"]
    },
    {
        "query": "hair loss and scalp weakness",
        "expected_botanicals": ["Eclipta prostrata (Eclipta alba)", "Phyllanthus emblica"]
    }
]

class EvalPipeline:
    def __init__(self):
        self.retrieval_service = RetrievalService()

    async def run_benchmark(self, k: int = 5) -> Dict[str, Any]:
        methods = ["keyword", "semantic", "hybrid"]
        results = {}

        for method in methods:
            all_relevant = []
            all_retrieved = []
            responses = []

            for item in EVAL_GROUND_TRUTH:
                query = item["query"]
                expected = set(item["expected_botanicals"])
                search_res = await self.retrieval_service.search(query=query, k=k, method=method)
                records = search_res.get("records", [])

                retrieved_botanicals = [r.botanicalName for r in records if r.botanicalName]

                all_relevant.append(expected)
                all_retrieved.append(retrieved_botanicals)
                responses.append({"records": [r.model_dump() for r in records]})

            precisions = [precision_at_k(rel, ret, k) for rel, ret in zip(all_relevant, all_retrieved)]
            recalls = [recall_at_k(rel, ret, k) for rel, ret in zip(all_relevant, all_retrieved)]
            mrr_score = mean_reciprocal_rank(all_relevant, all_retrieved)
            src_acc = source_attribution_accuracy(responses)
            qty_fid = quantity_fidelity(responses)
            unsupp = unsupported_claim_rate(responses)

            results[method] = {
                f"Precision@{k}": round(sum(precisions) / len(precisions), 3),
                f"Recall@{k}": round(sum(recalls) / len(recalls), 3),
                "MRR": round(mrr_score, 3),
                "SourceAttributionAccuracy": round(src_acc, 3),
                "QuantityFidelity": round(qty_fid, 3),
                "UnsupportedClaimRate": round(unsupp, 3),
            }

        return {
            "timestamp": datetime.utcnow().isoformat(),
            "queries_evaluated": len(EVAL_GROUND_TRUTH),
            "k": k,
            "methods": results,
        }
