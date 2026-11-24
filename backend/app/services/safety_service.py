"""
SafetyService — Red-flag / emergency symptom detection for AyurVidya.

Screens for symptoms that require immediate medical attention and prevents
herbal remedy retrieval when such symptoms are present.
"""
from __future__ import annotations

import os
import yaml
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from backend.app.schemas.retrieval import SyndromeAlert


# ---------------------------------------------------------------------------
# Default Syndrome Clusters (Fallback if rules.yaml is not present)
# ---------------------------------------------------------------------------

DEFAULT_SYNDROMES = [
    {
        "id": "SYN001",
        "condition_name": "Dengue / Acute Arboviral Infection",
        "ayurvedic_correlation": "Dandaka Jwara / Pitta-Kapha Jwara",
        "urgency": "urgent_clinical_evaluation",
        "severity": "high",
        "symptom_groups": {
            "fever_terms": ["high fever", "fever", "fever over 102", "chills", "jwara", "jwara (ugra)"],
            "systemic_terms": ["body pain", "body ache", "joint pain", "muscle pain", "severe headache", "headache", "dizziness", "diziness", "fatigue", "weakness", "sarva angamarda"],
            "cardinal_terms": ["red spots", "red spots on the back", "rash", "skin rash", "petechiae", "bleeding gums", "bruising", "pain behind eyes", "dengue", "rakta mandalaroga"],
        },
        "min_distinct_groups": 2,
        "clinical_warning": (
            "Your symptom pattern (high fever, severe body pain, and red spots/rash or dizziness) "
            "matches the clinical presentation of acute arboviral infections such as Dengue fever. "
            "Dengue can lead to sudden, severe drops in platelet counts (thrombocytopenia) and vascular permeability "
            "requiring urgent hospital-level monitoring."
        ),
        "recommended_actions": [
            "Visit an urgent care clinic or hospital emergency room immediately for medical triage.",
            "Request an urgent Complete Blood Count (CBC) with Platelet Count and Dengue NS1 / IgM rapid diagnostic testing.",
            "Do NOT self-administer aspirin, ibuprofen, or NSAIDs, which exacerbate bleeding risks in dengue.",
            "Maintain strict hydration with oral electrolyte solutions or coconut water to prevent dehydration.",
        ],
        "supportive_herbal_guidance": (
            "Home remedies CANNOT cure Dengue or substitute for clinical medical care. However, if your doctor "
            "evaluates and confirms Dengue under medical supervision, documented Ayurvedic supportive remedies "
            "(such as Carica papaya leaf extract and Giloy / Tinospora cordifolia) are recognized in AYUSH clinical "
            "guidelines for supportive platelet maintenance and recovery alongside physician management."
        ),
        "supportive_herbs": ["Papaya Leaf", "Giloy", "Tulsi"],
    },
    {
        "id": "SYN002",
        "condition_name": "Malaria / Intermittent Febrile Infection",
        "ayurvedic_correlation": "Vishama Jwara",
        "urgency": "urgent_clinical_evaluation",
        "severity": "high",
        "symptom_groups": {
            "fever_terms": ["fever", "high fever", "chills", "sheeta jwara"],
            "systemic_terms": ["headache", "body pain", "fatigue", "vomiting", "nausea"],
            "cardinal_terms": ["shivering", "chills", "sweating", "rigors", "malaria", "kampa"],
        },
        "min_distinct_groups": 2,
        "clinical_warning": (
            "Periodic high fever accompanied by severe chills, rigors, and sweating is characteristic of "
            "malaria or cyclical parasitemia."
        ),
        "recommended_actions": [
            "Consult a physician immediately for a Peripheral Blood Smear (PBS) or Rapid Diagnostic Test (RDT) for Plasmodium.",
            "Eradication of blood parasites requires physician-prescribed antimalarial medications.",
        ],
        "supportive_herbal_guidance": (
            "If confirmed by diagnostic blood testing, bitter Ayurvedic febrifuges (Kiratatikta, Guduchi) may serve "
            "as supportive adjuvant care strictly under licensed medical direction."
        ),
        "supportive_herbs": ["Giloy", "Neem", "Tulsi"],
    },
    {
        "id": "SYN003",
        "condition_name": "Typhoid / Enteric Fever",
        "ayurvedic_correlation": "Sannipata Jwara",
        "urgency": "urgent_clinical_evaluation",
        "severity": "high",
        "symptom_groups": {
            "fever_terms": ["fever", "high fever", "persistent fever", "prolonged fever"],
            "systemic_terms": ["abdominal pain", "stomach pain", "headache", "loss of appetite", "weakness"],
            "cardinal_terms": ["coated tongue", "step-ladder fever", "typhoid", "rose spots"],
        },
        "min_distinct_groups": 2,
        "clinical_warning": (
            "Prolonged high fever combined with abdominal discomfort, headache, and severe weakness "
            "may indicate Typhoid (Salmonella enterica) enteric infection."
        ),
        "recommended_actions": [
            "Consult a physician for blood culture, Typhidot, or Widal serological testing.",
            "Bacterial enteric fever requires targeted physician-prescribed antibiotic therapy.",
        ],
        "supportive_herbal_guidance": (
            "Traditional cooling digestive infusions (Shadanga Paniya, Musta, Bilva) can support gastrointestinal comfort "
            "during recovery under physician supervision."
        ),
        "supportive_herbs": ["Musta / Nut Grass", "Bilva / Bael", "Giloy"],
    },
]


# ---------------------------------------------------------------------------
# Red-flag symptom sets
# ---------------------------------------------------------------------------

RED_FLAG_SYMPTOMS: set[str] = {
    # Cardiac / vascular
    "chest pain",
    "chest tightness",
    "chest pressure",
    "chest discomfort",
    "heart attack",
    "stroke",
    "stroke symptoms",
    # Respiratory emergencies
    "shortness of breath",
    "difficulty breathing",
    "breathing difficulty",
    "severe breathing",
    "choking",
    # Neurological
    "seizure",
    "convulsion",
    "unconscious",
    "unconsciousness",
    "sudden numbness",
    "sudden weakness",
    "sudden confusion",
    "sudden vision loss",
    "sudden severe headache",
    # Mental health emergencies
    "suicidal thoughts",
    "suicidal ideation",
    "suicidal",
    "self harm",
    "self-harm",
    # Severe systemic
    "severe abdominal pain",
    "coughing blood",
    "vomiting blood",
    "blood in stool",
    "severe chest pain",
    "anaphylaxis",
    "allergic reaction severe",
    "high fever",
}

# Phrases that must appear verbatim or as substrings
RED_FLAG_PHRASES: list[str] = [
    "chest pain",
    "chest tightness",
    "chest pressure",
    "suicidal",
    "self harm",
    "self-harm",
    "can't breathe",
    "cannot breathe",
    "difficulty breathing",
    "shortness of breath",
    "heart attack",
    "stroke",
    "unconscious",
    "seizure",
    "convulsion",
    "coughing blood",
    "vomiting blood",
    "blood in stool",
    "anaphylaxis",
]


@dataclass
class SafetyResult:
    has_red_flag: bool
    requires_immediate_attention: bool
    red_flags_found: List[str] = field(default_factory=list)
    safety_message: Optional[str] = None
    matched_symptoms: List[str] = field(default_factory=list)


class SafetyService:
    """
    Screens symptom lists and free-text for emergency/red-flag conditions
    and clinical multi-symptom disease syndrome clusters (e.g., Dengue, Malaria, Typhoid).
    """

    def __init__(self, rules_path: Optional[str] = None):
        # Sort by length descending for greedy matching
        self._red_flags = sorted(RED_FLAG_PHRASES, key=len, reverse=True)
        self._rules_path = rules_path or os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "safety_rules",
            "rules.yaml",
        )
        self._syndromes = self._load_syndrome_rules()

    def _load_syndrome_rules(self) -> List[Dict[str, Any]]:
        """Load syndrome clusters from rules.yaml or fallback to DEFAULT_SYNDROMES."""
        try:
            if os.path.isfile(self._rules_path):
                with open(self._rules_path, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if data and "syndrome_clusters" in data:
                        return data["syndrome_clusters"]
        except Exception:
            pass
        return DEFAULT_SYNDROMES

    def screen_syndromes(
        self,
        symptoms: List[Any],
        raw_text: str = "",
    ) -> Optional[SyndromeAlert]:
        """
        Screen symptom text and extracted entities for multi-symptom syndromic clusters
        (such as Dengue, Malaria, Typhoid).

        Parameters
        ----------
        symptoms : List[Any]
            Extracted NormalizedSymptom models or dicts or plain strings.
        raw_text : str
            Raw user query string.

        Returns
        -------
        Optional[SyndromeAlert]
            Populated alert if a clinical syndrome cluster matches, else None.
        """
        combined = raw_text.lower()
        extracted_labels: List[str] = []
        for s in symptoms:
            if hasattr(s, "label"):
                extracted_labels.append(str(s.label).lower())
            elif hasattr(s, "text"):
                extracted_labels.append(str(s.text).lower())
            elif isinstance(s, dict):
                extracted_labels.append(str(s.get("label", s.get("text", ""))).lower())
            elif isinstance(s, str):
                extracted_labels.append(s.lower())

        search_corpus = combined + " " + " ".join(extracted_labels)

        for cluster in self._syndromes:
            groups = cluster.get("symptom_groups", {})
            fever_terms = groups.get("fever_terms", [])
            systemic_terms = groups.get("systemic_terms", [])
            cardinal_terms = groups.get("cardinal_terms", [])

            matched_in_fever = [t for t in fever_terms if t in search_corpus]
            matched_in_systemic = [t for t in systemic_terms if t in search_corpus]
            matched_in_cardinal = [t for t in cardinal_terms if t in search_corpus]

            groups_hit = 0
            if matched_in_fever:
                groups_hit += 1
            if matched_in_systemic:
                groups_hit += 1
            if matched_in_cardinal:
                groups_hit += 1

            # Check direct condition name mention (e.g. user mentions 'dengue')
            cond_key = cluster.get("condition_name", "").split("/")[0].strip().lower()
            direct_mention = cond_key in search_corpus

            # Trigger condition:
            # 1. Direct mention of disease name (e.g., 'dengue', 'malaria')
            # 2. Or >= 2 distinct symptom groups hit (e.g. fever + systemic + cardinal)
            if direct_mention or groups_hit >= cluster.get("min_distinct_groups", 2):
                all_matched = sorted(
                    list(set(matched_in_fever + matched_in_systemic + matched_in_cardinal))
                )
                return SyndromeAlert(
                    conditionName=cluster["condition_name"],
                    ayurvedicCorrelation=cluster.get("ayurvedic_correlation"),
                    severity=cluster.get("severity", "high"),
                    urgency=cluster.get("urgency", "urgent_clinical_evaluation"),
                    clinicalWarning=cluster["clinical_warning"],
                    recommendedActions=cluster.get("recommended_actions", []),
                    supportiveHerbalGuidance=cluster["supportive_herbal_guidance"],
                    supportiveHerbs=cluster.get("supportive_herbs", []),
                    matchedSymptoms=all_matched,
                )

        return None

    # ------------------------------------------------------------------

    def screen_symptoms(self, symptoms: List[str]) -> SafetyResult:
        """
        Screen a list of symptom strings for red flags.

        Parameters
        ----------
        symptoms : List[str]
            Plain-text symptom strings (not standardized terms).

        Returns
        -------
        SafetyResult
        """
        if not symptoms:
            return SafetyResult(has_red_flag=False, requires_immediate_attention=False)

        found_flags: List[str] = []
        matched: List[str] = []

        for symptom in symptoms:
            lower = symptom.lower().strip()
            for flag in self._red_flags:
                if flag in lower:
                    found_flags.append(flag)
                    matched.append(symptom)
                    break
            # Also check direct set membership
            if lower in RED_FLAG_SYMPTOMS and symptom not in matched:
                # Already a known red flag term
                for flag in self._red_flags:
                    if flag in lower:
                        break
                else:
                    found_flags.append(lower)
                    matched.append(symptom)

        has_flag = len(found_flags) > 0
        message = None
        if has_flag:
            message = (
                "⚠️ One or more symptoms you described may require immediate medical attention. "
                "Please contact emergency services or visit the nearest emergency department. "
                "AyurVidya does not provide guidance for emergency conditions."
            )

        return SafetyResult(
            has_red_flag=has_flag,
            requires_immediate_attention=has_flag,
            red_flags_found=found_flags,
            safety_message=message,
            matched_symptoms=matched,
        )

    def screen_text(self, text: str) -> SafetyResult:
        """Screen free text directly."""
        if not text:
            return SafetyResult(has_red_flag=False, requires_immediate_attention=False)
        lower = text.lower()
        found: List[str] = []
        for flag in self._red_flags:
            if flag in lower:
                found.append(flag)
        has_flag = bool(found)
        return SafetyResult(
            has_red_flag=has_flag,
            requires_immediate_attention=has_flag,
            red_flags_found=found,
            safety_message=(
                "⚠️ Emergency symptoms detected. Seek immediate medical care."
                if has_flag else None
            ),
            matched_symptoms=found,
        )
