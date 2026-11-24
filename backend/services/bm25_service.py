"""
BM25Service — Keyword-based retrieval using Okapi BM25.

Uses rank_bm25 library. Builds an inverted index over plant records.
"""
from __future__ import annotations

import re
from typing import List, Optional, Tuple

from rank_bm25 import BM25Okapi


def _tokenize(text: str) -> List[str]:
    """Simple whitespace + punctuation tokenizer, lowercased."""
    if not text:
        return []
    text = text.lower()
    tokens = re.findall(r"[a-z0-9]+", text)
    return tokens


class BM25Service:
    """
    Builds and queries a BM25 index over a list of plant records.

    Each record is indexed by concatenating its text fields
    (traditional_use, preparation_method, symptom_tags, common_name).
    """

    def __init__(self):
        self._bm25: Optional[BM25Okapi] = None
        self._records: List[dict] = []
        self._corpus_tokens: List[List[str]] = []

    # ------------------------------------------------------------------

    def build_index(self, records: List[dict]) -> None:
        """
        Build BM25 index from a list of record dicts.

        Parameters
        ----------
        records : List[dict]
            Each dict should have at least 'id' and text fields.
        """
        self._records = records

        if not records:
            self._bm25 = None
            self._corpus_tokens = []
            return

        corpus: List[str] = []
        for rec in records:
            parts = [
                rec.get("commonName", "") or "",
                rec.get("botanicalName", "") or "",
                rec.get("sanskritName", "") or "",
                rec.get("traditionalUse", "") or "",
                rec.get("preparationMethod", "") or "",
                " ".join(rec.get("symptomTags", []) or []),
            ]
            corpus.append(" ".join(parts))

        self._corpus_tokens = [_tokenize(doc) for doc in corpus]

        if all(len(t) == 0 for t in self._corpus_tokens):
            self._bm25 = None
            return

        self._bm25 = BM25Okapi(self._corpus_tokens)

    def search(self, query: str, k: int = 5) -> List[Tuple[dict, float]]:
        """
        Search the BM25 index.

        Parameters
        ----------
        query : str
            User query string.
        k : int
            Maximum number of results to return.

        Returns
        -------
        List[Tuple[dict, float]]
            List of (record_dict, score) sorted by score descending.
            Returns [] for empty query, k=0, or empty index.
        """
        if not query or not query.strip():
            return []
        if k == 0:
            return []
        if self._bm25 is None or not self._records:
            return []

        query_tokens = _tokenize(query)
        if not query_tokens:
            return []

        scores = self._bm25.get_scores(query_tokens)

        # Pair records with scores, filter zeros for unknown terms
        paired = list(zip(self._records, scores))
        # Filter very low scores (effectively 0)
        paired = [(rec, score) for rec, score in paired if score > 1e-10]
        paired.sort(key=lambda x: x[1], reverse=True)

        return paired[:k]

    @property
    def is_built(self) -> bool:
        return self._bm25 is not None

    @property
    def num_records(self) -> int:
        return len(self._records)
