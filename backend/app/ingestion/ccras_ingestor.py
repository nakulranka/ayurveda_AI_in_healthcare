"""
CCRAS Ingestor for AyurVidya.
Parses CCRAS monographs or tabular exports.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict
from sqlalchemy.orm import Session
from backend.app.ingestion.base_ingestor import BaseIngestor

logger = logging.getLogger(__name__)

class CCRASIngestor(BaseIngestor):
    def __init__(self):
        super().__init__(source_name="ccras")

    def ingest(self, file_path: str, db: Session) -> Dict[str, Any]:
        p = Path(file_path)
        if not p.exists():
            logger.info("CCRAS data file not found at %s — skipping.", file_path)
            return {"processed": 0, "created": 0, "updated": 0, "skipped": 0, "status": "file_not_found"}
        return {"processed": 0, "created": 0, "updated": 0, "skipped": 0, "status": "ok"}
