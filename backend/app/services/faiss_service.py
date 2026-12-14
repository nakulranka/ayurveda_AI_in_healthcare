"""
FAISSService — FAISS Inner-Product Index with Persistence, Metadata, and
exact NumPy IndexFlatIP fallback when the native faiss binary is blocked.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from backend.app.services.embedding_service import EMBEDDING_DIM, EmbeddingService

logger = logging.getLogger(__name__)

try:
    import faiss  # type: ignore

    _FAISS_AVAILABLE = True
    _FAISS_IMPORT_ERROR: Optional[str] = None
except (ImportError, OSError) as exc:
    faiss = None  # type: ignore
    _FAISS_AVAILABLE = False
    _FAISS_IMPORT_ERROR = str(exc)
    logger.warning(
        "Native faiss import failed (%s). Using exact NumPy IndexFlatIP fallback.",
        exc,
    )

INDEX_DIR = Path("backend/data/indexes")
INDEX_PATH = INDEX_DIR / "ayurveda.index"
META_PATH = INDEX_DIR / "ayurveda.meta.json"


class _NumpyFlatIPIndex:
    """Exact inner-product vector index matching faiss.IndexFlatIP behavior."""

    def __init__(self, dim: int = EMBEDDING_DIM):
        self.dim = dim
        self._vectors: np.ndarray = np.zeros((0, dim), dtype=np.float32)

    @property
    def ntotal(self) -> int:
        return int(self._vectors.shape[0])

    def add(self, x: np.ndarray) -> None:
        arr = np.ascontiguousarray(x, dtype=np.float32)
        if arr.ndim != 2 or arr.shape[1] != self.dim:
            raise ValueError(f"Expected shape (N, {self.dim}), got {arr.shape}")
        if self._vectors.shape[0] == 0:
            self._vectors = arr.copy()
        else:
            self._vectors = np.vstack([self._vectors, arr])

    def search(self, q: np.ndarray, k: int) -> Tuple[np.ndarray, np.ndarray]:
        q_arr = np.asarray(q, dtype=np.float32)
        if q_arr.ndim == 1:
            q_arr = q_arr.reshape(1, -1)
        if self.ntotal == 0 or k <= 0:
            n_q = q_arr.shape[0]
            return np.zeros((n_q, 0), dtype=np.float32), np.zeros((n_q, 0), dtype=np.int64)

        k_actual = min(k, self.ntotal)
        sims = q_arr @ self._vectors.T  # Exact inner product (cosine for normalized vectors)
        order = np.argsort(-sims, axis=1)[:, :k_actual]
        top_scores = np.take_along_axis(sims, order, axis=1).astype(np.float32)
        return top_scores, order.astype(np.int64)


class FAISSService:
    def __init__(self, embedding_service: Optional[EmbeddingService] = None, index_dir: Path = INDEX_DIR):
        self.embedding_service = embedding_service or EmbeddingService()
        self.index_dir = Path(index_dir)
        self.index_path = self.index_dir / "ayurveda.index"
        self.meta_path = self.index_dir / "ayurveda.meta.json"
        self.vectors_npy_path = self.index_dir / "ayurveda.vectors.npy"
        self._index: Optional[Any] = None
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

    def _create_flat_ip_index(self) -> Any:
        if _FAISS_AVAILABLE:
            return faiss.IndexFlatIP(EMBEDDING_DIM)
        return _NumpyFlatIPIndex(EMBEDDING_DIM)

    def build_index(self, records: List[Dict[str, Any]]) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self._records = records
        self._record_ids = [r.get("id", str(i)) for i, r in enumerate(records)]

        if not records:
            self._index = self._create_flat_ip_index()
            return

        texts = [self._record_to_text(r) for r in records]
        embeddings = self.embedding_service.encode(texts, normalize_embeddings=True)

        self._index = self._create_flat_ip_index()
        self._index.add(embeddings)
        self.save_index()
        logger.info("Vector index built and saved with %d vectors.", self._index.ntotal)

    def save_index(self) -> None:
        if self._index is None:
            return
        self.index_dir.mkdir(parents=True, exist_ok=True)
        if _FAISS_AVAILABLE and not isinstance(self._index, _NumpyFlatIPIndex):
            faiss.write_index(self._index, str(self.index_path))
        elif isinstance(self._index, _NumpyFlatIPIndex):
            np.save(self.vectors_npy_path, self._index._vectors)

        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump({
                "record_ids": self._record_ids,
                "records": self._records,
                "total": self._index.ntotal,
                "dim": EMBEDDING_DIM,
            }, f, ensure_ascii=False)
        logger.info("Saved vector index metadata to %s", self.meta_path)

    def _load_vectors_fallback(self, total: int, dim: int, records: List[Dict[str, Any]]) -> Optional[_NumpyFlatIPIndex]:
        idx = _NumpyFlatIPIndex(dim)
        if total == 0:
            return idx

        # 1. Extract exact float32 vectors from persisted FAISS IndexFlatIP ('IxFI') binary
        if self.index_path.exists():
            raw = self.index_path.read_bytes()
            payload_bytes = total * dim * 4
            if raw.startswith(b"IxFI") and len(raw) >= payload_bytes + 45:
                arr = np.frombuffer(
                    raw[len(raw) - payload_bytes :], dtype=np.float32
                ).reshape(total, dim).copy()
                if np.all(np.isfinite(arr)):
                    idx.add(arr)
                    return idx

        # 2. Load sibling .npy cache if written in fallback mode
        if self.vectors_npy_path.exists():
            arr = np.load(self.vectors_npy_path)
            if arr.shape == (total, dim) and np.all(np.isfinite(arr)):
                idx.add(arr.astype(np.float32))
                return idx

        # 3. Recompute via the same EmbeddingService as a last resort
        if records:
            texts = [self._record_to_text(r) for r in records]
            embeddings = self.embedding_service.encode(texts, normalize_embeddings=True)
            idx.add(embeddings)
            return idx

        return None

    def load_index(self) -> bool:
        if not self.meta_path.exists():
            return False
        try:
            with open(self.meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            self._record_ids = meta.get("record_ids", [])
            self._records = meta.get("records", [])
            total = int(meta.get("total", len(self._records)))
            dim = int(meta.get("dim", EMBEDDING_DIM))

            if _FAISS_AVAILABLE and self.index_path.exists():
                self._index = faiss.read_index(str(self.index_path))
                logger.info("Loaded persistent FAISS index: %d vectors.", self._index.ntotal)
                return True

            fallback_idx = self._load_vectors_fallback(total, dim, self._records)
            if fallback_idx is not None:
                self._index = fallback_idx
                logger.info(
                    "Loaded persistent vector index via exact NumPy IndexFlatIP fallback: %d vectors.",
                    self._index.ntotal,
                )
                return True
            return False
        except Exception as e:
            logger.error("Failed to load vector index: %s", e)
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
