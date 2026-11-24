"""
BM25Service — Inverted Index and Okapi BM25 Keyword Search with Persistence.
"""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from rank_bm25 import BM25Okapi

logger = logging.getLogger(__name__)

INDEX_DIR = Path("backend/data/indexes")
BM25_PATH = INDEX_DIR / "bm25_corpus.json"

STOPWORDS = frozenset({
    "the", "a", "an", "is", "in", "of", "for", "to", "and", "or", "with", "using", "as",
    "on", "at", "by", "from", "this", "that", "it", "its", "be", "are", "was", "were",
    "have", "has", "had", "do", "does", "did", "will", "would", "could", "should", "may",
    "might", "can", "not", "no", "nor", "so", "yet", "both", "either", "neither",
    "i", "my", "your", "their", "our", "his", "her", "we", "you", "they", "he", "she",
})

def tokenize(text: str) -> List[str]:
    if not text:
        return []
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]

class BM25Service:
    def __init__(self, index_dir: Path = INDEX_DIR):
        self.index_dir = Path(index_dir)
        self.corpus_path = self.index_dir / "bm25_corpus.json"
        self._bm25: Optional[BM25Okapi] = None
        self._records: List[Dict[str, Any]] = []
        self._corpus_tokens: List[List[str]] = []

    def _record_to_text(self, rec: Dict[str, Any]) -> str:
        parts = [
            rec.get("common_name") or rec.get("commonName") or "",
            rec.get("botanical_name") or rec.get("botanicalName") or "",
            rec.get("sanskrit_name") or rec.get("sanskritName") or "",
            rec.get("traditional_use_summary") or rec.get("traditionalUse") or "",
            rec.get("preparation_method") or rec.get("preparationMethod") or "",
            " ".join(rec.get("indications") or []),
        ]
        return " ".join([p for p in parts if p]).strip()

    def build_index(self, records: List[Dict[str, Any]]) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self._records = records

        if not records:
            self._bm25 = None
            self._corpus_tokens = []
            return

        self._corpus_tokens = [tokenize(self._record_to_text(r)) for r in records]
        self._bm25 = BM25Okapi(self._corpus_tokens)
        self.save_index()
        logger.info("BM25 index built and saved for %d records.", len(records))

    def save_index(self) -> None:
        if not self._records:
            return
        self.index_dir.mkdir(parents=True, exist_ok=True)
        with open(self.corpus_path, "w", encoding="utf-8") as f:
            json.dump({
                "records": self._records,
                "corpus_tokens": self._corpus_tokens
            }, f, ensure_ascii=False)
        logger.info("Saved BM25 corpus to %s", self.corpus_path)

    def load_index(self) -> bool:
        if not self.corpus_path.exists():
            return False
        try:
            with open(self.corpus_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._records = data.get("records", [])
            self._corpus_tokens = data.get("corpus_tokens", [])
            if self._corpus_tokens:
                self._bm25 = BM25Okapi(self._corpus_tokens)
            logger.info("Loaded persistent BM25 index: %d documents.", len(self._records))
            return True
        except Exception as e:
            logger.error("Failed to load BM25 index: %s", e)
            return False

    def search(self, query: str, k: int = 10) -> List[Tuple[Dict[str, Any], float]]:
        if self._bm25 is None:
            if not self.load_index():
                return []

        tokens = tokenize(query)
        if not tokens or self._bm25 is None:
            return []

        scores = self._bm25.get_scores(tokens)
        ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)

        results: List[Tuple[Dict[str, Any], float]] = []
        for idx, score in ranked[:k]:
            if score > 0 and idx < len(self._records):
                results.append((self._records[idx], float(score)))

        return results

    def is_ready(self) -> bool:
        return self._bm25 is not None
