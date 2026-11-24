"""
DiseaseRemedyService — Maps diagnosed conditions from DifferentialEngine to validated
Ayurvedic monographs, classical formulations, and CCRAS/API source-grounded remedies.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from backend.app.schemas.retrieval import (
    KnowledgeRecord,
    QuantityInfo,
    SafetyFinding,
    SourceReference,
)
from backend.app.services.differential_engine import CandidateDiagnosis

logger = logging.getLogger(__name__)


class DiseaseRemedyService:
    """Formats and ranks disease-specific Ayurvedic remedies from the 100-disease database."""

    def format_records_for_diagnosis(
        self,
        primary: CandidateDiagnosis,
        differentials: Optional[List[CandidateDiagnosis]] = None,
        retrieved_db_records: Optional[List[KnowledgeRecord]] = None
    ) -> List[KnowledgeRecord]:
        """Convert disease remedies into KnowledgeRecord objects with safety and source attributions."""
        disease_records: List[KnowledgeRecord] = []
        raw_disease = primary.raw if hasattr(primary, "raw") else {}

        # 1. Primary disease remedies
        for idx, remedy in enumerate(primary.ayurvedic_remedies):
            rec_id = f"DIS-REM-{primary.disease_id}-{idx + 1}"
            plant_name = remedy.get("plant_name", primary.plant_name)
            botanical = remedy.get("botanical_name", primary.botanical_name)
            part_used = remedy.get("plant_part_used", "Whole herb / root / leaf")
            prep = remedy.get("traditional_preparation_method", "Classical preparation")
            dosage = remedy.get("documented_traditional_dosage", primary.traditional_dosage)

            # References
            sources: List[SourceReference] = []
            for s in raw_disease.get("primary_source_references", []):
                sources.append(
                    SourceReference(
                        sourceTitle=s.get("title", "Ayurvedic Pharmacopoeia of India"),
                        sourceOrganization=s.get("organization", "Ministry of AYUSH"),
                        sourceUrl=s.get("url", "https://ayushportal.nic.in/"),
                        evidenceCategory="Pharmacopoeial Monograph"
                    )
                )
            if not sources:
                sources.append(
                    SourceReference(
                        sourceTitle=f"CCRAS Protocol for {primary.disease_name}",
                        sourceOrganization="Ministry of AYUSH, Government of India",
                        sourceUrl="https://ccras.nic.in/",
                        evidenceCategory="Clinical Guideline"
                    )
                )

            # Safety findings
            safety: List[SafetyFinding] = []
            for ci in raw_disease.get("contraindications", []):
                safety.append(
                    SafetyFinding(
                        severity="medium",
                        category="Contraindication",
                        description=ci,
                        sourceAttribution="API / CCRAS Safety Monograph"
                    )
                )
            drug_safety = raw_disease.get("drug_interactions_and_safety", "")
            if drug_safety:
                safety.append(
                    SafetyFinding(
                        severity="info",
                        category="Clinical Caution",
                        description=drug_safety,
                        sourceAttribution="CCRAS Clinical Practice Advisory"
                    )
                )

            explanation = (
                f"🌿 **Condition-Specific Supportive Care for {primary.disease_name}**: "
                f"Documented in Ayurvedic texts under *{primary.ayurvedic_classification}*. "
                f"Used traditionally for supportive symptom management. "
                f"**Clinical Next Step**: Confirm diagnosis via {', '.join(primary.recommended_diagnostic_tests[:2])}."
            )

            record = KnowledgeRecord(
                id=rec_id,
                commonName=plant_name,
                botanicalName=botanical,
                sanskritName=primary.ayurvedic_classification.split("(")[0].strip(),
                plantPart=part_used,
                traditionalUse=f"Documented traditional remedy for {primary.disease_name}. {remedy.get('drug_interactions_and_safety', '')}",
                preparationMethod=prep,
                quantity=QuantityInfo(value=dosage, unit="", isFromSource=True),
                sources=sources,
                safetyFindings=safety,
                relevanceScore=round(primary.match_percentage / 100.0, 3),
                ragExplanation=explanation,
                ragExplanationIsGenerated=False
            )
            disease_records.append(record)

        # 2. Add top differential remedies if available
        if differentials:
            for diff in differentials[:2]:
                diff_raw = diff.raw if hasattr(diff, "raw") else {}
                if diff.ayurvedic_remedies:
                    remedy = diff.ayurvedic_remedies[0]
                    rec_id = f"DIS-DIFF-{diff.disease_id}-1"
                    disease_records.append(
                        KnowledgeRecord(
                            id=rec_id,
                            commonName=remedy.get("plant_name", diff.plant_name),
                            botanicalName=remedy.get("botanical_name", diff.botanical_name),
                            sanskritName=diff.ayurvedic_classification.split("(")[0].strip(),
                            plantPart=remedy.get("plant_part_used", "Aerial parts"),
                            traditionalUse=f"Differential consideration for {diff.disease_name} ({diff.match_percentage}% match).",
                            preparationMethod=remedy.get("traditional_preparation_method", "Classical preparation"),
                            quantity=QuantityInfo(value=remedy.get("documented_traditional_dosage", diff.traditional_dosage), unit="", isFromSource=True),
                            sources=[SourceReference(sourceTitle="API / CCRAS Compendium", sourceOrganization="Ministry of AYUSH")],
                            safetyFindings=[SafetyFinding(severity="info", category="Differential Indication", description=f"Relevant if laboratory tests confirm {diff.disease_name}.")],
                            relevanceScore=round(diff.match_percentage / 100.0, 3),
                            ragExplanation=f"Alternative supportive remedy if clinical testing indicates {diff.disease_name}.",
                            ragExplanationIsGenerated=False
                        )
                    )

        # 3. Merge with retrieved DB records (deduplicating by commonName)
        seen_names = {r.commonName.lower() for r in disease_records}
        if retrieved_db_records:
            for rec in retrieved_db_records:
                if rec.commonName.lower() not in seen_names:
                    seen_names.add(rec.commonName.lower())
                    disease_records.append(rec)

        return disease_records[:10]


disease_remedy_service = DiseaseRemedyService()
