"""
EmbeddingService — 384-dimensional dense semantic embedding service.

Primary mode: HuggingFace Transformers AutoModel + AutoTokenizer with mean pooling
and L2-normalization on `sentence-transformers/all-MiniLM-L6-v2`.
Fallback mode: Deterministic character n-gram hash vectorizer (if offline or model unavailable).
"""
from __future__ import annotations

import hashlib
import logging
import re
from typing import List, Union

import numpy as np

logger = logging.getLogger(__name__)

EMBEDDING_DIM = 384
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

class EmbeddingService:
    def __init__(self, model_name: str = MODEL_NAME, fallback_enabled: bool = True):
        self.model_name = model_name
        self.fallback_enabled = fallback_enabled
        self._tokenizer = None
        self._model = None
        self._initialized = False
        self._use_fallback = False

    def _init_model(self):
        if self._initialized:
            return
        try:
            import torch
            from transformers import AutoModel, AutoTokenizer

            logger.info("Loading embedding model %s via HuggingFace Transformers...", self.model_name)
            try:
                self._tokenizer = AutoTokenizer.from_pretrained(self.model_name, local_files_only=True)
                self._model = AutoModel.from_pretrained(self.model_name, local_files_only=True)
            except Exception:
                self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self._model = AutoModel.from_pretrained(self.model_name)
            self._model.eval()
            self._initialized = True
            self._use_fallback = False
            logger.info("Embedding model loaded successfully.")
        except Exception as exc:
            if self.fallback_enabled:
                logger.warning("Could not load neural embedding model (%s). Using deterministic hash fallback: %s", self.model_name, exc)
                self._use_fallback = True
                self._initialized = True
            else:
                logger.error("Failed to load embedding model and fallback disabled: %s", exc)
                raise

    def _mean_pooling(self, model_output, attention_mask):
        import torch
        token_embeddings = model_output[0]  # First element of model_output contains all token embeddings
        input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
        return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)

    def _hash_vector(self, text: str) -> np.ndarray:
        vec = np.zeros(EMBEDDING_DIM, dtype=np.float64)
        if not text or not text.strip():
            return vec.astype(np.float32)

        lower = text.lower()
        tokens = re.findall(r"[a-z0-9]+", lower)
        for token in tokens:
            for n in (2, 3):
                for i in range(len(token) - n + 1):
                    gram = token[i: i + n]
                    digest = hashlib.md5(gram.encode()).digest()
                    for byte_idx, byte_val in enumerate(digest[:8]):
                        idx = (byte_val * 7 + byte_idx * 13 + hash(gram)) % EMBEDDING_DIM
                        vec[idx] += byte_val / 255.0

        norm = np.linalg.norm(vec)
        if norm > 1e-9:
            vec /= norm
        return vec.astype(np.float32)

    def encode(self, texts: Union[str, List[str]], normalize_embeddings: bool = True, batch_size: int = 32) -> np.ndarray:
        self._init_model()
        if isinstance(texts, str):
            texts = [texts]

        if not texts:
            return np.zeros((0, EMBEDDING_DIM), dtype=np.float32)

        if self._use_fallback:
            arrs = [self._hash_vector(t) for t in texts]
            return np.vstack(arrs).astype(np.float32)

        import torch
        all_embeddings = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            encoded = self._tokenizer(
                batch, padding=True, truncation=True, max_length=256, return_tensors="pt"
            )
            with torch.no_grad():
                output = self._model(**encoded)
            pooled = self._mean_pooling(output, encoded["attention_mask"])
            emb = pooled.cpu().numpy().astype(np.float32)

            if normalize_embeddings:
                norms = np.linalg.norm(emb, axis=1, keepdims=True)
                norms = np.where(norms == 0, 1e-9, norms)
                emb = emb / norms

            all_embeddings.append(emb)

        return np.vstack(all_embeddings).astype(np.float32)

    def encode_single(self, text: str) -> np.ndarray:
        return self.encode([text])[0]
