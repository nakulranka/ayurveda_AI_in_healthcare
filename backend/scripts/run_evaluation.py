"""
Evaluation Runner Script for AyurVidya.

Executes quantitative benchmark comparing BM25 vs FAISS vs Hybrid RRF.
Saves machine-readable report to `backend/evaluation/results/eval_latest.json`.
"""
from __future__ import annotations

import asyncio
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from backend.app.database import get_session_factory
from backend.app.models.ingestion import EvaluationRecord
from backend.evaluation.eval_pipeline import EvalPipeline

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("EvalRunner")

async def main():
    logger.info("Starting quantitative evaluation benchmark across retrieval methods...")
    pipeline = EvalPipeline()
    report = await pipeline.run_benchmark(k=5)

    out_dir = Path("backend/evaluation/results")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "eval_latest.json"

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    logger.info("Benchmark complete. Results saved to %s", out_file)

    # Print summary table
    print("\n" + "=" * 80)
    print("AYURVIDYA RETRIEVAL EVALUATION BENCHMARK RESULTS (K=5)")
    print("=" * 80)
    headers = ["Method", "Precision@5", "Recall@5", "MRR", "Source Attrib", "Qty Fidelity", "Unsupported"]
    print(f"{headers[0]:<12} | {headers[1]:<12} | {headers[2]:<10} | {headers[3]:<8} | {headers[4]:<13} | {headers[5]:<12} | {headers[6]:<11}")
    print("-" * 88)

    for method, metrics in report["methods"].items():
        print(
            f"{method:<12} | "
            f"{metrics['Precision@5']:<12.3f} | "
            f"{metrics['Recall@5']:<10.3f} | "
            f"{metrics['MRR']:<8.3f} | "
            f"{metrics['SourceAttributionAccuracy']:<13.3f} | "
            f"{metrics['QuantityFidelity']:<12.3f} | "
            f"{metrics['UnsupportedClaimRate']:<11.3f}"
        )
    print("=" * 80 + "\n")

    # Save to database
    try:
        SessionFactory = get_session_factory()
        db = SessionFactory()
        hybrid_metrics = report["methods"]["hybrid"]
        eval_record = EvaluationRecord(
            id=str(datetime.utcnow().timestamp()),
            eval_date=datetime.utcnow(),
            retrieval_method="hybrid",
            precision_at_k=str(hybrid_metrics["Precision@5"]),
            recall_at_k=str(hybrid_metrics["Recall@5"]),
            mrr=str(hybrid_metrics["MRR"]),
            source_attribution_accuracy=str(hybrid_metrics["SourceAttributionAccuracy"]),
            quantity_fidelity=str(hybrid_metrics["QuantityFidelity"]),
            unsupported_claim_rate=str(hybrid_metrics["UnsupportedClaimRate"]),
            eval_dataset_version="1.0",
            notes="Automated benchmark run comparing BM25, FAISS, and Hybrid RRF fusion.",
        )
        db.add(eval_record)
        db.commit()
        db.close()
        logger.info("Evaluation record recorded in database.")
    except Exception as e:
        logger.warning("Could not persist EvaluationRecord to database: %s", e)

if __name__ == "__main__":
    asyncio.run(main())
