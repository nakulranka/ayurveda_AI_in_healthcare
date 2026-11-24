"""
Symptoms router for AyurVidya.

Routes
------
POST /api/v1/symptoms/submit   – Full pipeline: NLP → safety → retrieval → RAG
POST /api/v1/symptoms/extract  – NLP extraction only (no retrieval)
GET  /api/v1/symptoms/suggestions – Return common symptom chips for the UI
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, Request, status

from backend.app.schemas.retrieval import (
    DifferentialDiagnosisItem,
    NormalizedSymptom,
    RetrievalResponse,
    SymptomSubmission,
    SyndromeAlert,
)
from backend.app.dependencies import (
    get_nlp_service,
    get_retrieval_service,
    get_rag_service,
    get_safety_service,
)
from backend.app.services.differential_engine import (
    CandidateDiagnosis,
    differential_engine,
)
from backend.app.services.disease_remedy_service import disease_remedy_service
from backend.app.services.symptom_normalizer import symptom_normalizer

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/symptoms", tags=["Symptoms"])

# ---------------------------------------------------------------------------
# Red-flag keyword set (expanded safety terms)
# ---------------------------------------------------------------------------
RED_FLAG_KEYWORDS: frozenset[str] = frozenset(
    {
        "chest pain",
        "heart attack",
        "stroke",
        "unconscious",
        "seizure",
        "suicidal",
        "suicide",
        "overdose",
        "difficulty breathing",
        "can't breathe",
        "cannot breathe",
        "severe bleeding",
        "blood in stool",
        "coughing blood",
        "vomiting blood",
        "loss of consciousness",
        "paralysis",
        "anaphylaxis",
        "emergency",
    }
)

# ---------------------------------------------------------------------------
# Suggestion chips
# ---------------------------------------------------------------------------
SYMPTOM_SUGGESTIONS: List[str] = [
    "Fever",
    "Headache",
    "Fatigue",
    "Cough",
    "Digestive issues",
    "Joint pain",
    "Skin rash",
    "Stress",
    "Insomnia",
    "Nausea",
    "Loss of appetite",
    "Back pain",
    "Inflammation",
    "Anxiety",
    "Cold symptoms",
    "Acidity",
    "Constipation",
    "Hair loss",
    "Eye irritation",
    "Respiratory issues",
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _has_red_flag(text: str) -> bool:
    lower = text.lower()
    return any(kw in lower for kw in RED_FLAG_KEYWORDS)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.post(
    "/submit",
    response_model=RetrievalResponse,
    summary="Full pipeline: symptom submission → knowledge retrieval",
)
async def submit_symptoms(
    payload: SymptomSubmission,
    request: Request,
    nlp_service=Depends(get_nlp_service),
    retrieval_service=Depends(get_retrieval_service),
    rag_service=Depends(get_rag_service),
    safety_service=Depends(get_safety_service),
) -> RetrievalResponse:
    """
    End-to-end symptom processing pipeline:

    1. Extract & normalise symptoms via NLP service.
    2. **Safety pre-check** – if an acute red-flag keyword is detected, return an
       immediate emergency response with a ``safetyAlert`` and empty records list.
    3. **Syndromic disease cluster detection** – checks whether symptoms match
       potential multi-symptom diseases like Dengue, Malaria, or Typhoid requiring
       immediate medical triage and doctor tests.
    4. Retrieve relevant Ayurvedic records (hybrid BM25 + FAISS), prioritizing
       supportive care remedies if a syndrome is recognized.
    5. Generate RAG explanations for each record via the LLM service.
    6. Post-validate quantities for source-grounding.
    7. Return a fully-populated :class:`RetrievalResponse`.
    """
    request_id: str = getattr(request.state, "request_id", "unknown")
    combined_text = payload.rawText
    if payload.selectedChips:
        combined_text = combined_text + " " + " ".join(payload.selectedChips)

    logger.info("Symptom submission [%s]: %.120s…", request_id, combined_text)

    # ------------------------------------------------------------------
    # Step 1 – Advanced Symptom Normalization & Extraction
    # ------------------------------------------------------------------
    try:
        norm_result = symptom_normalizer.normalize(combined_text)
        normalized_symptoms: List[NormalizedSymptom] = []
        seen_terms = set()
        for sm in norm_result.present_symptoms:
            if sm.canonical_id not in seen_terms:
                seen_terms.add(sm.canonical_id)
                normalized_symptoms.append(
                    NormalizedSymptom(
                        label=sm.canonical_name,
                        standardizedTerm=sm.ayurvedic_name,
                        confidence=sm.confidence,
                        negated=sm.negated,
                        severity=sm.severity
                    )
                )

        # Fallback to legacy regex extractor if normalizer found nothing
        if not normalized_symptoms:
            normalized_symptoms = await nlp_service.extract(combined_text)

    except Exception as exc:
        logger.error("NLP extraction failed [%s]: %s", request_id, exc, exc_info=True)
        return RetrievalResponse(
            requestId=request_id,
            originalText=payload.rawText,
            status="error",
            errorMessage="Symptom extraction failed. Please try again.",
            timestamp=_utc_now_iso(),
        )

    # ------------------------------------------------------------------
    # Step 2 – Safety pre-check (Acute Emergency Red Flags)
    # ------------------------------------------------------------------
    if _has_red_flag(combined_text):
        logger.warning("Red-flag detected [%s]", request_id)
        return RetrievalResponse(
            requestId=request_id,
            originalText=payload.rawText,
            normalizedSymptoms=normalized_symptoms,
            records=[],
            totalResults=0,
            status="success",
            safetyAlert=(
                "⚠️ Your symptoms may indicate a medical emergency. "
                "Please seek immediate professional medical attention or call "
                "emergency services. Do not rely on herbal remedies for urgent conditions."
            ),
            timestamp=_utc_now_iso(),
        )

    # ------------------------------------------------------------------
    # Step 3 – 100-Disease Weighted Differential Diagnosis Engine
    # ------------------------------------------------------------------
    diff_result = differential_engine.diagnose(combined_text)
    primary = diff_result.primary_diagnosis

    diff_items: List[DifferentialDiagnosisItem] = []
    primary_item: Optional[DifferentialDiagnosisItem] = None

    for cand in diff_result.all_scored[:5]:
        item = DifferentialDiagnosisItem(
            diseaseId=cand.disease_id,
            diseaseName=cand.disease_name,
            alternativeNames=cand.alternative_names,
            diseaseCategory=cand.disease_category,
            matchPercentage=cand.match_percentage,
            confidenceTier=cand.confidence_tier,
            matchedSymptoms=cand.matched_symptoms,
            unmatchedKeySymptoms=cand.unmatched_key_symptoms,
            distinguishingFeatures=cand.distinguishing_features,
            recommendedDiagnosticTests=cand.recommended_diagnostic_tests,
            emergencyWarningSigns=cand.emergency_warning_signs,
            ayurvedicClassification=cand.ayurvedic_classification,
            primaryHerb=cand.plant_name,
            botanicalName=cand.botanical_name,
            traditionalDosage=cand.traditional_dosage,
            ayurvedicRemedies=cand.ayurvedic_remedies,
        )
        diff_items.append(item)
        if primary and cand.disease_id == primary.disease_id:
            primary_item = item

    # Build clinically grounded syndrome alert for the identified primary disease
    syndrome_alert: Optional[SyndromeAlert] = None
    if primary and primary.match_percentage >= 40.0:
        warning_str = (
            f"Entered symptoms suggest possible {primary.disease_name} ({primary.match_percentage}% match, {primary.confidence_tier}). "
            f"Distinguishing features: {primary.distinguishing_features} "
        )
        if primary.emergency_warning_signs:
            warning_str += f"Red-flag warning signs: {'; '.join(primary.emergency_warning_signs[:2])}."

        syndrome_alert = SyndromeAlert(
            conditionName=f"{primary.disease_name} ({primary.ayurvedic_classification})",
            ayurvedicCorrelation=primary.ayurvedic_classification,
            severity="critical" if primary.emergency_warning_signs else "high",
            urgency="Physician clinical evaluation and laboratory testing required prior to starting home remedies",
            clinicalWarning=warning_str,
            recommendedActions=[
                f"Consult a medical doctor for laboratory confirmation: {', '.join(primary.recommended_diagnostic_tests[:3])}",
                "Do not delay conventional diagnosis or medical care",
                "Ensure proper rest, hydration, and symptom monitoring"
            ],
            supportiveHerbalGuidance=(
                f"If clinically confirmed as {primary.disease_name} under a physician's care, "
                f"classical Ayurvedic literature and CCRAS advisories document {primary.plant_name} ({primary.botanical_name}) "
                f"as a supportive adjuvant alongside standard treatment."
            ),
            supportiveHerbs=[primary.plant_name] + [r.get("plant_name", "") for r in primary.ayurvedic_remedies if r.get("plant_name")],
            matchedSymptoms=primary.matched_symptoms,
        )

    # ------------------------------------------------------------------
    # Step 4 – Hybrid Retrieval (Dense FAISS MiniLM-L6-v2 + BM25)
    # ------------------------------------------------------------------
    try:
        query_text = combined_text
        if primary:
            query_text = f"{combined_text} {primary.disease_name} {primary.plant_name}"

        retrieval_result = await retrieval_service.retrieve(
            symptoms=normalized_symptoms,
            raw_text=query_text,
            method="hybrid",
            k=10,
        )
        db_records = retrieval_result.get("records", [])
        retrieval_method = retrieval_result.get("method", "hybrid")

        # Map disease-specific monograph remedies and merge with DB records
        if primary:
            records = disease_remedy_service.format_records_for_diagnosis(
                primary=primary,
                differentials=diff_result.differential_candidates,
                retrieved_db_records=db_records
            )
        else:
            records = db_records

    except Exception as exc:
        logger.error("Retrieval failed [%s]: %s", request_id, exc, exc_info=True)
        return RetrievalResponse(
            requestId=request_id,
            originalText=payload.rawText,
            normalizedSymptoms=normalized_symptoms,
            status="error",
            errorMessage="Knowledge retrieval failed. Please try again.",
            timestamp=_utc_now_iso(),
        )

    # ------------------------------------------------------------------
    # Step 5 – Quantity post-validation
    # ------------------------------------------------------------------
    try:
        records = await retrieval_service.validate_quantities(records)
    except Exception as exc:
        logger.warning("Quantity validation failed [%s]: %s", request_id, exc)

    # ------------------------------------------------------------------
    # Step 6 – Return response
    # ------------------------------------------------------------------
    return RetrievalResponse(
        requestId=request_id,
        originalText=payload.rawText,
        normalizedSymptoms=normalized_symptoms,
        records=records,
        totalResults=len(records),
        retrievalMethod=retrieval_method,
        status="success",
        syndromeAlert=syndrome_alert,
        safetyAlert=diff_result.emergency_alert,
        differentialDiagnoses=diff_items,
        primaryDiagnosis=primary_item,
        followUpQuestions=diff_result.follow_up_questions,
        clinicalSummary=diff_result.clinical_summary,
        timestamp=_utc_now_iso(),
    )


@router.post(
    "/extract",
    response_model=List[NormalizedSymptom],
    summary="NLP symptom extraction only (no retrieval)",
)
async def extract_symptoms(
    payload: SymptomSubmission,
    nlp_service=Depends(get_nlp_service),
) -> List[NormalizedSymptom]:
    """
    Run only the NLP extraction step and return the list of normalised symptoms.
    Useful for client-side validation and chip auto-population.
    """
    combined_text = payload.rawText
    if payload.selectedChips:
        combined_text = combined_text + " " + " ".join(payload.selectedChips)

    try:
        return await nlp_service.extract(combined_text)
    except Exception as exc:
        logger.error("NLP extract endpoint failed: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="NLP service temporarily unavailable.",
        ) from exc


@router.get(
    "/suggestions",
    response_model=List[str],
    summary="Return common symptom chip suggestions for the UI",
)
async def get_suggestions() -> List[str]:
    """Return the static list of common symptom chips shown in the frontend."""
    return SYMPTOM_SUGGESTIONS
