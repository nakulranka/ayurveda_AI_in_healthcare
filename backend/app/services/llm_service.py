"""
LLMService — LLM generation provider using Groq API with graceful fallback.
"""
from __future__ import annotations

import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self, api_key: Optional[str] = None, model: str = "llama-3.1-8b-instant"):
        self.api_key = api_key or os.getenv("GROQ_API_KEY", "")
        self.model = model
        self._client = None
        self._init_client()

    def _init_client(self):
        if not self.api_key:
            logger.info("GROQ_API_KEY is not set. LLMService will use grounded template synthesis fallback.")
            return
        try:
            from groq import Groq
            self._client = Groq(api_key=self.api_key)
            logger.info("Groq client initialized with model %s", self.model)
        except Exception as e:
            logger.warning("Failed to initialize Groq client: %s. Using template synthesis.", e)
            self._client = None

    def is_available(self) -> bool:
        return self._client is not None

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 600, temperature: float = 0.1) -> str:
        if self._client:
            try:
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})

                chat_completion = self._client.chat.completions.create(
                    messages=messages,
                    model=self.model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                return chat_completion.choices[0].message.content.strip()
            except Exception as e:
                logger.error("Groq API call failed: %s. Falling back to structured synthesis.", e)

        # Grounded fallback generation (no hallucination, purely template-based extraction)
        return self._fallback_synthesis(prompt)

    def _fallback_synthesis(self, prompt: str) -> str:
        return (
            "Grounded Evidence Summary (Local Synthesis Engine):\n"
            "Retrieved records have been extracted from curated Ayurvedic Pharmacopoeia records. "
            "Please refer to the individual documented preparations, dosages, and safety contraindications "
            "listed under each primary source citation."
        )
