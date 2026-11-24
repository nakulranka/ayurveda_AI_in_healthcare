"""
Master Ingestion Script for AyurVidya.

Usage:
    python backend/scripts/run_ingestion.py [--source seed|imppat|ccras|all]
"""
from __future__ import annotations

import argparse
import logging
import sys
import uuid
from datetime import datetime
from pathlib import Path

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from backend.app.database import get_session_factory, init_db
from backend.app.ingestion.seed_ingestor import SeedIngestor
from backend.app.ingestion.imppat_ingestor import IMPPATIngestor
from backend.app.ingestion.ccras_ingestor import CCRASIngestor
from backend.app.models.ingestion import IngestionJob

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("IngestionRunner")

def run_ingestion(source: str = "all"):
    logger.info("Initializing database schema...")
    init_db()

    SessionFactory = get_session_factory()
    db = SessionFactory()

    job = IngestionJob(
        id=str(uuid.uuid4()),
        source_db=source,
        started_at=datetime.utcnow(),
        status="running",
        run_by="cli",
    )
    db.add(job)
    db.commit()

    total_created = 0
    total_updated = 0
    total_skipped = 0
    total_processed = 0

    try:
        if source in ("seed", "all"):
            seed_file = "backend/data/raw/ayurveda_seed_data.json"
            logger.info("Running Seed Ingestor on %s...", seed_file)
            ingestor = SeedIngestor()
            res = ingestor.ingest(seed_file, db)
            total_processed += res.get("processed", 0)
            total_created += res.get("created", 0)
            total_updated += res.get("updated", 0)
            total_skipped += res.get("skipped", 0)

        if source in ("imppat", "all"):
            imppat_file = "backend/data/raw/imppat/imppat_dump.csv"
            logger.info("Running IMPPAT Ingestor...")
            ingestor = IMPPATIngestor()
            res = ingestor.ingest(imppat_file, db)
            total_processed += res.get("processed", 0)

        if source in ("ccras", "all"):
            ccras_file = "backend/data/raw/ccras/ccras_data.json"
            logger.info("Running CCRAS Ingestor...")
            ingestor = CCRASIngestor()
            res = ingestor.ingest(ccras_file, db)
            total_processed += res.get("processed", 0)

        job.status = "completed"
        job.completed_at = datetime.utcnow()
        job.records_processed = total_processed
        job.records_created = total_created
        job.records_updated = total_updated
        job.records_skipped = total_skipped
        db.commit()

        logger.info(
            "=== Ingestion Finished Successfully ===\n"
            "Processed: %d\nCreated:   %d\nUpdated:   %d\nSkipped:   %d",
            total_processed, total_created, total_updated, total_skipped
        )
    except Exception as e:
        logger.error("Ingestion failed: %s", e, exc_info=True)
        job.status = "failed"
        job.completed_at = datetime.utcnow()
        db.commit()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run AyurVidya data ingestion")
    parser.add_argument("--source", choices=["seed", "imppat", "ccras", "all"], default="all")
    args = parser.parse_args()
    run_ingestion(args.source)
