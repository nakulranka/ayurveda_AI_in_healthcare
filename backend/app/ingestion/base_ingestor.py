"""
Base Ingestor abstract class for knowledge ingestion.
"""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

class BaseIngestor(ABC):
    """Abstract ingestor defining idempotent contract for all data sources."""

    def __init__(self, source_name: str):
        self.source_name = source_name

    @abstractmethod
    def ingest(self, file_path: str, db: Session) -> Dict[str, Any]:
        """
        Ingest records from file_path into the provided database session.
        Returns dict of metrics: processed, created, updated, skipped, errors.
        """
        pass
