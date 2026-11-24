"""
FAISSService — FAISS Inner-Product Index with Persistence and Metadata.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import faiss
import numpy as np

from backend.app.services.embedding_service import EMBEDDING_DIM, EmbeddingService

logger = logging.getLogger(__name__)

INDEX_DIR = Path("backend/data/indexes")
INDEX_PATH = INDEX_DIR / "ayurveda.index"
META_PATH = INDEX_DIR / "ayurveda.meta.json"

class FAISSService:
    def __init__(self, embedding_service: Optional[EmbeddingService] = None, index_dir: Path = INDEX_DIR):
        self.embedding_service = embedding_service or EmbeddingService()
        self.index_dir = Path(index_dir)
        self.index_path = self.index_dir / "ayurveda.index"
        self.meta_path = self.index_dir / "ayurveda.meta.json"
        self._index: Optional[faiss.IndexFlatIP] = None
        self._records: List[Dict[str, Any]] = []
        self._record_ids: List[str] = []

    def _record_to_text(self, r: Dict[str, Any]) -> str:
        parts = [
            r.get("common_name") or r.get("commonName") or "",
            r.get("botanical_name") or r.get("botanicalName") or "",
            r.get("sanskrit_name") or r.get("sanskritName") or "",
            r.get("plant_part") or r.get("plantPart") or "",
            r.get("traditional_use_summary") or r.get("traditionalUse") or "",
            " ".join(r.get("indications") or []),
            r.get("preparation_method") or r.get("preparationMethod") or "",
        ]
        return " ".join([p for p in parts if p]).strip()

    def build_index(self, records: List[Dict[str, Any]]) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self._records = records
        self._record_ids = [r.get("id", str(i)) for i, r in enumerate(records)]

        if not records:
            self._index = faiss.IndexFlatIP(EMBEDDING_DIM)
            return

        texts = [self._record_to_text(r) for r in records]
        embeddings = self.embedding_service.encode(texts, normalize_embeddings=True)

        self._index = faiss.IndexFlatIP(EMBEDDING_DIM)
        self._index.add(embeddings)
        self.save_index()
        logger.info("FAISS index built and saved with %d vectors.", self._index.ntotal)

    def save_index(self) -> None:
        if self._index is None:
            return
        self.index_dir.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self._index, str(self.index_path))
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump({
                "record_ids": self._record_ids,
                "records": self._records,
                "total": self._index.ntotal,
                "dim": EMBEDDING_DIM
            }, f, ensure_ascii=False)
        logger.info("Saved FAISS index to %s and metadata to %s", self.index_path, self.meta_path)

    def load_index(self) -> bool:
        if not self.index_path.exists() or not self.meta_path.exists():
            return False
        try:
            self._index = faiss.read_index(str(self.index_path))
            with open(self.meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            self._record_ids = meta.get("record_ids", [])
            self._records = meta.get("records", [])
            logger.info("Loaded persistent FAISS index: %d vectors.", self._index.ntotal)
            return True
        except Exception as e:
            logger.error("Failed to load FAISS index: %s", e)
            return False

    def search(self, query: str, k: int = 10) -> List[Tuple[Dict[str, Any], float]]:
        if self._index is None or self._index.ntotal == 0:
            if not self.load_index():
                return []

        if not query or not query.strip():
            return []

        q_emb = self.embedding_service.encode([query], normalize_embeddings=True)
        k_actual = min(k, self._index.ntotal)
        scores, indices = self._index.search(q_emb, k_actual)

        results: List[Tuple[Dict[str, Any], float]] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self._records):
                continue
            rec = self._records[idx]
            results.append((rec, float(score)))
        return results

    def is_ready(self) -> bool:
        return self._index is not None and self._index.ntotal > 0
