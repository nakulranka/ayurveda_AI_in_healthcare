"""
SafetyService — Red-flag / emergency symptom detection for AyurVidya.

Screens for symptoms that require immediate medical attention and prevents
herbal remedy retrieval when such symptoms are present.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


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
    Screens symptom lists and free-text for emergency/red-flag conditions.
    When red flags are found, the retrieval pipeline should return no records.
    """

    def __init__(self):
        # Sort by length descending for greedy matching
        self._red_flags = sorted(RED_FLAG_PHRASES, key=len, reverse=True)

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
