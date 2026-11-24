"""
FAISSService — Semantic retrieval using FAISS flat inner-product index.

Works with EmbeddingService to provide approximate nearest-neighbour search
over plant records based on embedding similarity.
"""
from __future__ import annotations

import os
import pickle
import tempfile
from typing import List, Optional, Tuple

import faiss
import numpy as np

from .embedding_service import EmbeddingService, EMBEDDING_DIM


class FAISSService:
    """
    Manages a FAISS flat (exact) inner-product index for plant records.

    For normalised embeddings, inner product == cosine similarity.
    """

    def __init__(self, embedding_service: Optional[EmbeddingService] = None):
        self._emb = embedding_service or EmbeddingService()
        self._index: Optional[faiss.IndexFlatIP] = None
        self._records: List[dict] = []

    # ------------------------------------------------------------------

    def build_index(self, records: List[dict]) -> None:
        """
        Build FAISS index from a list of record dicts.

        Each record is embedded by concatenating its text fields.
        The index is rebuilt from scratch each call.
        """
        self._records = records

        if not records:
            self._index = faiss.IndexFlatIP(EMBEDDING_DIM)
            return

        texts = [self._record_to_text(r) for r in records]
        embeddings = self._emb.encode(texts, normalize_embeddings=True)

        self._index = faiss.IndexFlatIP(EMBEDDING_DIM)
        self._index.add(embeddings)

    def search(self, query: str, k: int = 5) -> List[Tuple[dict, float]]:
        """
        Semantic search over the FAISS index.

        Parameters
        ----------
        query : str
        k : int

        Returns
        -------
        List[Tuple[dict, float]]  — (record, score) sorted by score desc.
        """
        if self._index is None or self._index.ntotal == 0:
            return []
        if not query or not query.strip():
            return []
        if k <= 0:
            return []

        q_emb = self._emb.encode([query], normalize_embeddings=True)
        actual_k = min(k, self._index.ntotal)
        scores, indices = self._index.search(q_emb, actual_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            results.append((self._records[idx], float(score)))

        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def save(self, path: str) -> None:
        """Save index + metadata to disk."""
        faiss.write_index(self._index, path + ".faiss")
        with open(path + ".meta", "wb") as f:
            pickle.dump(self._records, f)

    def load(self, path: str) -> None:
        """Load index + metadata from disk."""
        self._index = faiss.read_index(path + ".faiss")
        with open(path + ".meta", "rb") as f:
            self._records = pickle.load(f)

    @property
    def num_records(self) -> int:
        return len(self._records)

    @property
    def is_built(self) -> bool:
        return self._index is not None

    # ------------------------------------------------------------------
    # Private helpers

    def _record_to_text(self, record: dict) -> str:
        """Flatten record fields into a single string for embedding."""
        parts = [
            record.get("commonName", "") or "",
            record.get("botanicalName", "") or "",
            record.get("sanskritName", "") or "",
            record.get("traditionalUse", "") or "",
            record.get("preparationMethod", "") or "",
            " ".join(record.get("symptomTags", []) or []),
        ]
        return " ".join(p for p in parts if p)
