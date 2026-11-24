"""
IngestionService — Service layer wrapper for administrative ingestion operations.
"""
from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

class IngestionService:
    def __init__(self, retrieval_service: Optional[Any] = None):
        self.retrieval_service = retrieval_service

    async def run_async(self, source: str = "all") -> Dict[str, Any]:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._run_sync, source)

    def _run_sync(self, source: str) -> Dict[str, Any]:
        from backend.scripts.run_ingestion import run_ingestion as execute_ingestion
        execute_ingestion(source=source)
        if self.retrieval_service:
            from backend.scripts.build_index import build_all_indexes
            build_all_indexes()
            self.retrieval_service._ensure_loaded()
        return {"status": "completed", "source": source}
