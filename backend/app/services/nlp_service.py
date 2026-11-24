"""
NLPService — Pure-regex/rule-based symptom extraction for AyurVidya.

Avoids spaCy/NLTK dependency; uses curated symptom lexicon + negation detection.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class ExtractedSymptom:
    """Represents a single extracted symptom."""
    text: str                        # Raw matched text
    standardized_term: Optional[str] # Canonical/Ayurvedic term
    negated: bool = False
    severity: Optional[str] = None   # mild | moderate | severe | None
    confidence: float = 1.0
    span_start: int = 0
    span_end: int = 0


# ---------------------------------------------------------------------------
# Symptom lexicon  (symptom_phrase -> ayurvedic_term)
# ---------------------------------------------------------------------------

SYMPTOM_LEXICON: dict[str, str] = {
    # Respiratory
    "dry cough": "Kasa (Vataja)",
    "cough": "Kasa",
    "wet cough": "Kasa (Kaphaja)",
    "productive cough": "Kasa (Kaphaja)",
    "throat irritation": "Kanthashula",
    "sore throat": "Kanthashula",
    "throat pain": "Kanthashula",
    "throat discomfort": "Kanthashula",
    "runny nose": "Pratishyaya",
    "nasal congestion": "Pratishyaya",
    "stuffy nose": "Pratishyaya",
    "shortness of breath": "Shwasa",
    "breathing difficulty": "Shwasa",
    "wheezing": "Shwasa (Tamaka)",
    "chest pain": "Hridroga",
    "chest tightness": "Hridroga",
    "chest discomfort": "Hridroga",
    "chest pressure": "Hridroga",
    # Digestive
    "indigestion": "Ajirna",
    "bloating": "Adhmana",
    "stomach pain": "Shula",
    "abdominal pain": "Shula",
    "stomach ache": "Shula",
    "nausea": "Hrillasa",
    "vomiting": "Chardi",
    "diarrhea": "Atisara",
    "constipation": "Vibandha",
    "acid reflux": "Amlapitta",
    "heartburn": "Amlapitta",
    "flatulence": "Adhmana",
    "loss of appetite": "Aruchi",
    # General / Systemic
    "fever": "Jwara",
    "high fever": "Jwara (Ugra)",
    "low-grade fever": "Jwara (Manda)",
    "headache": "Shiroroga",
    "head pain": "Shiroroga",
    "migraine": "Ardhavabhedaka",
    "fatigue": "Klama",
    "tiredness": "Klama",
    "weakness": "Daurbalya",
    "body ache": "Sarva Angamarda",
    "body pain": "Sarva Angamarda",
    "joint pain": "Sandhishula",
    "arthritis": "Amavata",
    "muscle pain": "Mamsashula",
    # Skin
    "red spots on the back": "Rakta Mandalaroga",
    "red spots": "Rakta Mandalaroga / Petechiae",
    "petechiae": "Rakta Mandalaroga",
    "skin irritation": "Kushtha",
    "skin rash": "Kushtha",
    "rash": "Kushtha (Twak Vikara)",
    "itching": "Kandu",
    "eczema": "Vicharchika",
    # Neurological / Sensory / Systemic
    "dizziness": "Bhrama",
    "diziness": "Bhrama",
    "chills": "Sheeta Jwara",
    "fever with chills": "Sheeta Jwara",
    "shivering": "Kampa",
    "sweating": "Svedadhikya",
    "pain behind eyes": "Netrashula",
    "severe body pain": "Tivra Angamarda",
    # Mental
    "anxiety": "Chittodvega",
    "stress": "Manasa Dukha",
    "insomnia": "Anidra",
    "sleep problems": "Anidra",
    "depression": "Vishada",
    "suicidal thoughts": "Vishada (Severe)",
    "suicidal ideation": "Vishada (Severe)",
    "suicidal": "Vishada (Severe)",
    # Urinary
    "urinary tract infection": "Mutrakricchra",
    "burning urination": "Mutrakricchra",
    # Cardiac / Red flags
    "heart attack": "Hridayaghata",
    "stroke": "Pakshaghata",
    "stroke symptoms": "Pakshaghata",
    "unconscious": "Murcha",
    "unconsciousness": "Murcha",
    "seizure": "Apasmara",
    "convulsion": "Apasmara",
    "difficulty breathing": "Shwasa",
}

# Negation trigger words / phrases
NEGATION_TRIGGERS = [
    r"\bno\b",
    r"\bnot\b",
    r"\bnever\b",
    r"\bwithout\b",
    r"\bdenies\b",
    r"\bdenied\b",
    r"\babsent\b",
    r"\blacking\b",
    r"\bfree of\b",
    r"\bnegative for\b",
]

SEVERITY_PATTERNS = {
    "severe": r"\b(severe|very severe|extremely|intense|excruciating|terrible|awful)\b",
    "moderate": r"\b(moderate|moderately|quite|rather)\b",
    "mild": r"\b(mild|mildly|slight|slightly|a little|minor|low-grade)\b",
}


# ---------------------------------------------------------------------------
# NLPService
# ---------------------------------------------------------------------------

class NLPService:
    """
    Rule-based symptom extraction service.
    Extracts symptoms from free-text, detects negation and severity.
    """

    def __init__(self):
        # Build sorted list of phrases (longest first for greedy match)
        self._phrases = sorted(SYMPTOM_LEXICON.keys(), key=len, reverse=True)
        # Compile negation regex
        self._neg_re = re.compile(
            "|".join(NEGATION_TRIGGERS), re.IGNORECASE
        )
        # Compile severity regexes
        self._severity_re = {
            level: re.compile(pat, re.IGNORECASE)
            for level, pat in SEVERITY_PATTERNS.items()
        }

    # ------------------------------------------------------------------

    def extract_symptoms(self, text: str) -> List[ExtractedSymptom]:
        """
        Extract symptoms from free text.

        Parameters
        ----------
        text : str
            User-provided symptom description.

        Returns
        -------
        List[ExtractedSymptom]
            Possibly empty list; never raises.
        """
        if not text or not text.strip():
            return []

        lower = text.lower()
        results: List[ExtractedSymptom] = []
        covered: list[tuple[int, int]] = []  # spans already matched

        for phrase in self._phrases:
            # Find all occurrences of this phrase
            for m in re.finditer(re.escape(phrase), lower):
                start, end = m.start(), m.end()
                # Skip if already covered by a longer phrase
                if any(cs <= start and ce >= end for cs, ce in covered):
                    continue

                # Negation window: 40 chars before the phrase
                pre_window = lower[max(0, start - 40): start]
                neg_match = self._neg_re.search(pre_window)
                negated = False
                if neg_match:
                    # Negation stops at clause boundary (e.g. 'but', 'however', 'although', ';')
                    between = pre_window[neg_match.end():]
                    if not re.search(r"\b(but|however|although|yet|except)\b|[;,]", between):
                        negated = True

                # Severity: look in a window around the match
                context = lower[max(0, start - 30): end + 30]
                severity: Optional[str] = None
                for level, pat in self._severity_re.items():
                    if pat.search(context):
                        severity = level
                        break

                symptom = ExtractedSymptom(
                    text=phrase,
                    standardized_term=SYMPTOM_LEXICON[phrase],
                    negated=negated,
                    severity=severity,
                    confidence=1.0,
                    span_start=start,
                    span_end=end,
                )
                results.append(symptom)
                covered.append((start, end))

        # Sort by position in text
        results.sort(key=lambda s: s.span_start)
        return results

    def get_non_negated_terms(self, text: str) -> List[str]:
        """Return only standardized terms of non-negated symptoms."""
        return [
            s.standardized_term
            for s in self.extract_symptoms(text)
            if not s.negated and s.standardized_term
        ]

    async def extract(self, text: str) -> List[Any]:
        """
        Async adapter returning NormalizedSymptom schema objects expected by routers.
        """
        from backend.app.schemas.retrieval import NormalizedSymptom
        extracted = self.extract_symptoms(text)
        results = []
        for s in extracted:
            results.append(
                NormalizedSymptom(
                    label=s.text,
                    standardizedTerm=s.standardized_term,
                    confidence=s.confidence,
                    negated=s.negated,
                    severity=s.severity,
                )
            )
        return results
