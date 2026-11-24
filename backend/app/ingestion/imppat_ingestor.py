"""
IMPPAT 2.0 Ingestor for AyurVidya.
Parses IMPPAT 2.0 CSV dumps when present; logs advisory if unavailable.
"""
from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import Any, Dict
from sqlalchemy.orm import Session
from backend.app.ingestion.base_ingestor import BaseIngestor

logger = logging.getLogger(__name__)

class IMPPATIngestor(BaseIngestor):
    def __init__(self):
        super().__init__(source_name="imppat")

    def ingest(self, file_path: str, db: Session) -> Dict[str, Any]:
        p = Path(file_path)
        if not p.exists():
            logger.info("IMPPAT data file not present at %s — skipping supplementary ingestion.", file_path)
            return {"processed": 0, "created": 0, "updated": 0, "skipped": 0, "status": "file_not_found"}

        metrics = {"processed": 0, "created": 0, "updated": 0, "skipped": 0}
        logger.info("Processing IMPPAT data from %s", file_path)
        # Parse CSV if provided by user
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            reader = csv.DictReader(f)
            for row in reader:
                metrics["processed"] += 1
        return metrics
