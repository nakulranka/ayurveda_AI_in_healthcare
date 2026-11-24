"""
Pydantic 2.x schemas for AyurVidya API — mirrors frontend data-model.js contracts exactly.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Differential Diagnosis schemas
# ---------------------------------------------------------------------------

class DifferentialDiagnosisItem(BaseModel):
    """Structured clinical differential candidate from the 100-disease diagnostic engine."""

    diseaseId: str
    diseaseName: str
    alternativeNames: List[str] = Field(default_factory=list)
    diseaseCategory: str
    matchPercentage: float
    confidenceTier: str
    matchedSymptoms: List[str] = Field(default_factory=list)
    unmatchedKeySymptoms: List[str] = Field(default_factory=list)
    distinguishingFeatures: Optional[str] = None
    recommendedDiagnosticTests: List[str] = Field(default_factory=list)
    emergencyWarningSigns: List[str] = Field(default_factory=list)
    ayurvedicClassification: Optional[str] = None
    primaryHerb: Optional[str] = None
    botanicalName: Optional[str] = None
    traditionalDosage: Optional[str] = None
    ayurvedicRemedies: List[Dict[str, Any]] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Input schemas
# ---------------------------------------------------------------------------

class SymptomSubmission(BaseModel):
    """Payload sent by the user when describing their symptoms."""

    rawText: str = Field(
        ...,
        min_length=3,
        max_length=2000,
        description="Free-text symptom description entered by the user.",
    )
    selectedChips: Optional[List[str]] = Field(
        default_factory=list,
        description="Pre-defined symptom chips selected from the UI.",
    )


class SearchRequest(BaseModel):
    """Generic search payload used by keyword / semantic / hybrid endpoints."""

    query: str = Field(..., min_length=1, description="Search query string.")
    k: int = Field(default=10, ge=1, le=50, description="Number of results to return.")
    method: Optional[str] = Field(default="hybrid", description="Retrieval method hint.")


# ---------------------------------------------------------------------------
# NLP output schemas
# ---------------------------------------------------------------------------

class NormalizedSymptom(BaseModel):
    """A single symptom extracted and normalised from raw user text."""

    label: str
    standardizedTerm: Optional[str] = None
    confidence: float = Field(ge=0.0, le=1.0)
    negated: bool = False
    severity: Optional[str] = None


# ---------------------------------------------------------------------------
# Source & evidence schemas
# ---------------------------------------------------------------------------

class SourceReference(BaseModel):
    """Bibliographic reference attached to a knowledge record."""

    sourceTitle: str
    sourceOrganization: str
    sourceUrl: Optional[str] = None
    recordId: Optional[str] = None
    supportingExcerpt: Optional[str] = None
    # e.g. "Traditional text", "Clinical study", "Review article"
    evidenceCategory: Optional[str] = None
    # e.g. "Database", "Journal", "Compendium"
    sourceType: Optional[str] = None


# ---------------------------------------------------------------------------
# Safety schemas
# ---------------------------------------------------------------------------

class SafetyFinding(BaseModel):
    """A single safety signal attached to a knowledge record."""

    severity: Literal["high", "medium", "low", "info"]
    category: str
    description: str
    sourceAttribution: Optional[str] = None


class SyndromeAlert(BaseModel):
    """Structured clinical alert when a multi-symptom disease constellation is recognized."""

    conditionName: str
    ayurvedicCorrelation: Optional[str] = None
    severity: Literal["critical", "high", "medium"] = "high"
    urgency: str
    clinicalWarning: str
    recommendedActions: List[str] = Field(default_factory=list)
    supportiveHerbalGuidance: str
    supportiveHerbs: List[str] = Field(default_factory=list)
    matchedSymptoms: List[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Quantity schemas
# ---------------------------------------------------------------------------

class QuantityInfo(BaseModel):
    """Dosage / quantity information with conflict tracking."""

    value: Optional[str] = None
    unit: Optional[str] = None
    isFromSource: bool = False
    hasConflict: bool = False
    conflictingSources: List[str] = Field(default_factory=list)
    conflictDetails: Optional[str] = None


# ---------------------------------------------------------------------------
# Core knowledge record
# ---------------------------------------------------------------------------

class KnowledgeRecord(BaseModel):
    """A single Ayurvedic remedy record returned from the retrieval pipeline."""

    id: str
    commonName: str
    botanicalName: Optional[str] = None
    sanskritName: Optional[str] = None
    plantPart: Optional[str] = None
    traditionalUse: Optional[str] = None
    preparationMethod: Optional[str] = None
    quantity: Optional[QuantityInfo] = None
    sources: List[SourceReference] = Field(default_factory=list)
    safetyFindings: List[SafetyFinding] = Field(default_factory=list)
    relevanceScore: Optional[float] = None
    ragExplanation: Optional[str] = None
    ragExplanationIsGenerated: bool = False
    missingFields: Optional[dict] = None


# ---------------------------------------------------------------------------
# Top-level API response
# ---------------------------------------------------------------------------

class RetrievalResponse(BaseModel):
    """Full response returned by POST /api/v1/symptoms/submit."""

    requestId: str
    originalText: str
    normalizedSymptoms: List[NormalizedSymptom] = Field(default_factory=list)
    records: List[KnowledgeRecord] = Field(default_factory=list)
    retrievalMethod: Optional[Literal["keyword", "semantic", "hybrid", "rag"]] = None
    totalResults: int = 0
    status: Literal["success", "partial", "error", "no_results"] = "success"
    errorMessage: Optional[str] = None
    timestamp: Optional[str] = None
    isDemoData: bool = False
    # Populated when a red-flag safety keyword is detected in the symptoms
    safetyAlert: Optional[str] = None
    # Populated when a multi-symptom clinical syndrome/disease pattern is recognized
    syndromeAlert: Optional[SyndromeAlert] = None
    # 100-disease weighted differential diagnosis outputs
    differentialDiagnoses: List[DifferentialDiagnosisItem] = Field(default_factory=list)
    primaryDiagnosis: Optional[DifferentialDiagnosisItem] = None
    followUpQuestions: List[str] = Field(default_factory=list)
    clinicalSummary: Optional[str] = None


# ---------------------------------------------------------------------------
# Research / evaluation schemas
# ---------------------------------------------------------------------------

class ResearchMetrics(BaseModel):
    """Retrieval evaluation metrics surfaced on the research dashboard."""

    precisionAtK: Optional[float] = None
    recallAtK: Optional[float] = None
    mrr: Optional[float] = None
    sourceAttributionAccuracy: Optional[float] = None
    quantityFidelity: Optional[float] = None
    unsupportedClaimRate: Optional[float] = None
    evaluationDate: Optional[str] = None
    hasData: bool = False
