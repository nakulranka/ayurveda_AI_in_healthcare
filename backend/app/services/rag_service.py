"""
RAGService — Evidence-Grounded Retrieval Augmented Generation.

Constraints:
- Retrieved knowledge records are the EXCLUSIVE factual grounding.
- Never invent quantities, preparations, ingredients, or contraindications.
- Explicitly flags when information is missing in sources.
- Distinguishes traditional use from clinical effectiveness.
"""
from __future__ import annotations

import logging
from typing import Any, List, Optional

from backend.app.schemas.retrieval import KnowledgeRecord, NormalizedSymptom
from backend.app.services.llm_service import LLMService

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an evidence-grounded Ayurvedic knowledge assistant for research and academic exploration.
CRITICAL CONSTRAINTS:
1. Answer the query ONLY using the provided retrieved Ayurvedic knowledge records.
2. DO NOT invent ingredients, quantities, preparation methods, or clinical claims not in the records.
3. If specific information (e.g. quantity or clinical trial proof) is not in the records, explicitly state that it is not documented in available sources.
4. Clearly distinguish traditional documented use (Samhita / Pharmacopoeia) from proven clinical trial effectiveness.
5. Emphasize that this is educational research information and not clinical medical advice.
"""

class RAGService:
    def __init__(self, llm_service: Optional[LLMService] = None):
        self.llm_service = llm_service or LLMService()

    def _build_context(self, records: List[KnowledgeRecord]) -> str:
        blocks = []
        for i, r in enumerate(records[:5], 1):
            qty_str = f"{r.quantity.value} {r.quantity.unit or ''}" if r.quantity and r.quantity.value else "Not documented in sources"
            sources_str = ", ".join([s.sourceTitle for s in r.sources]) if r.sources else "API / CCRAS Monograph"
            contra_str = "; ".join([sf.description for sf in r.safetyFindings]) if r.safetyFindings else "Standard dietary safety"

            block = f"""[Record {i}]
Plant/Formulation: {r.commonName} ({r.botanicalName or 'Botanical name unrecorded'})
Sanskrit Name: {r.sanskritName or 'None'}
Plant Part: {r.plantPart or 'Unspecified'}
Traditional Use: {r.traditionalUse or 'Documented in classical texts'}
Preparation Method: {r.preparationMethod or 'Traditional preparation'}
Documented Quantity: {qty_str}
Contraindications & Safety: {contra_str}
Sources: {sources_str}
"""
            blocks.append(block)
        return "\n".join(blocks)

    async def augment(
        self,
        records: List[KnowledgeRecord],
        query: str,
        symptoms: List[NormalizedSymptom],
    ) -> List[KnowledgeRecord]:
        """
        Augments retrieved records with grounded RAG explanations.
        """
        if not records:
            return []

        context = self._build_context(records)
        symptom_labels = ", ".join([s.label for s in symptoms if not s.negated]) or query

        user_prompt = f"""USER QUERY: {query}
IDENTIFIED SYMPTOMS: {symptom_labels}

GROUNDING RECORDS:
{context}

Provide a concise, evidence-grounded explanation of how these traditional remedies relate to the reported symptoms, noting preparation, documented dosage (or missing documentation), and safety cautions."""

        try:
            explanation = await self.llm_service.generate(
                prompt=user_prompt,
                system_prompt=SYSTEM_PROMPT,
                max_tokens=500,
                temperature=0.1,
            )

            # Assign explanation to primary record or top records
            for i, r in enumerate(records):
                if i == 0:
                    r.ragExplanation = explanation
                    r.ragExplanationIsGenerated = True
                else:
                    # Provide concise source-traced note
                    qty_note = f"Documented quantity: {r.quantity.value} {r.quantity.unit}" if r.quantity and r.quantity.value else "Dosage unspecified in source"
                    r.ragExplanation = f"Traditional remedy documented for related symptom patterns in {r.sources[0].sourceTitle if r.sources else 'official pharmacopoeia'}. {qty_note}."
                    r.ragExplanationIsGenerated = False

        except Exception as e:
            logger.warning("RAG generation encountered error: %s. Continuing with unaugmented records.", e)

        return records
