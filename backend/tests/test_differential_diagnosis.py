"""
Comprehensive Differential Diagnosis Validation Suite — 200+ Automated Tests
Verifies:
1. Exact 100 disease dataset compliance across all 26 clinical fields.
2. User Test Case 1 (Jaundice) vs User Test Case 2 (Gastroenteritis).
3. Zero false Dengue identifications for non-Dengue diseases.
4. Symptom normalizer colloquial terms, typos, and negation boundaries.
5. All 100 diseases tested across both characteristic and typical combination queries (200 test cases).
6. End-to-end API integration and contract conformance.
"""

import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services.differential_engine import differential_engine, CandidateDiagnosis
from backend.app.services.symptom_normalizer import symptom_normalizer
from backend.data.diseases.disease_definitions import (
    DISEASES_LIST,
    REQUIRED_FIELDS,
    validate_all_diseases,
)

DATASET_FILE = Path("backend/data/diseases/diseases_100.json")


# ── Fixtures & Setup ──

@pytest.fixture(scope="session")
def all_100_diseases():
    with open(DATASET_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="session")
def test_client():
    return TestClient(app)


# ── PART 1: Dataset Integrity & Schema Compliance (Tests 1-2) ──

def test_dataset_contains_exactly_115_distinct_diseases(all_100_diseases):
    """Verify exact count of 115 distinct diseases with no duplicate IDs or names."""
    assert len(all_100_diseases) == 115, f"Expected 115 diseases, got {len(all_100_diseases)}"
    seen_ids = set()
    seen_names = set()
    for d in all_100_diseases:
        did = d["disease_id"]
        dname = d["disease_name"]
        assert did not in seen_ids, f"Duplicate ID: {did}"
        assert dname not in seen_names, f"Duplicate Name: {dname}"
        seen_ids.add(did)
        seen_names.add(dname)


def test_every_disease_has_all_26_mandatory_fields(all_100_diseases):
    """Verify that every one of the 100 diseases contains all 26 required fields with non-empty content."""
    for d in all_100_diseases:
        for field in REQUIRED_FIELDS:
            assert field in d, f"Missing {field} in {d['disease_id']}"
            assert d[field] is not None, f"Field {field} is None in {d['disease_id']}"
            if isinstance(d[field], (list, str)):
                assert len(d[field]) > 0, f"Field {field} is empty in {d['disease_id']}"


# ── PART 2: Core User Test Cases (Tests 3-6) ──

def test_user_case_1_jaundice_never_identifies_dengue():
    """
    Test Case 1: 'Yellowing of skin and eyes, dark urine, pale stools, fatigue and abdominal pain.'
    MUST identify Viral Hepatitis / Jaundice, and MUST NOT identify Dengue Fever.
    """
    query = "Yellowing of skin and eyes, dark urine, pale stools, fatigue and abdominal pain."
    result = differential_engine.diagnose(query)

    assert result.primary_diagnosis is not None
    primary_name = result.primary_diagnosis.disease_name
    primary_id = result.primary_diagnosis.disease_id

    # Must be hepatic / jaundice related
    assert any(h in primary_name for h in ["Hepatitis", "Jaundice", "Kamala", "Liver", "Gallstones"])
    assert primary_id != "DIS-001", "False Dengue identified for Jaundice symptoms!"
    assert primary_name != "Dengue Fever", "False Dengue identified for Jaundice symptoms!"

    # Dengue should not even be in top 3
    top_3_names = [d.disease_name for d in result.all_scored[:3]]
    assert "Dengue Fever" not in top_3_names


def test_user_case_2_gastroenteritis_never_identifies_dengue():
    """
    Test Case 2: 'Nausea, vomiting, diarrhea and abdominal cramps.'
    MUST identify Acute Gastroenteritis / GI infection, and MUST NOT identify Dengue Fever.
    """
    query = "Nausea, vomiting, diarrhea and abdominal cramps."
    result = differential_engine.diagnose(query)

    assert result.primary_diagnosis is not None
    primary_name = result.primary_diagnosis.disease_name
    primary_id = result.primary_diagnosis.disease_id

    assert any(g in primary_name for g in ["Gastroenteritis", "Food Poisoning", "Dysentery", "Giardiasis", "Cholera"])
    assert primary_id != "DIS-001", "False Dengue identified for Gastroenteritis symptoms!"
    assert primary_name != "Dengue Fever", "False Dengue identified for Gastroenteritis symptoms!"

    top_3_names = [d.disease_name for d in result.all_scored[:3]]
    assert "Dengue Fever" not in top_3_names


def test_case_3_dengue_positive_identification():
    """
    Dengue Test Case: 'high fever, severe body ache, petechial rash, retro-orbital pain'
    MUST identify Dengue Fever with high confidence.
    """
    query = "high fever, severe body ache, petechial rash, retro-orbital pain"
    result = differential_engine.diagnose(query)

    assert result.primary_diagnosis is not None
    assert result.primary_diagnosis.disease_id == "DIS-001"
    assert result.primary_diagnosis.disease_name == "Dengue Fever"
    assert result.primary_diagnosis.match_percentage >= 70.0


def test_case_4_rheumatoid_arthritis_identification():
    """Symmetrical small joint swelling and morning stiffness > 1 hour must identify Rheumatoid Arthritis."""
    query = "symmetric joint pain and swelling in hands, morning stiffness lasting greater than 1 hour, fatigue"
    result = differential_engine.diagnose(query)

    assert result.primary_diagnosis is not None
    assert result.primary_diagnosis.disease_name == "Rheumatoid Arthritis"
    assert result.primary_diagnosis.disease_id == "DIS-088"


def test_case_5_chickenpox_identification():
    """Itchy fluid-filled blisters with fever must identify Chickenpox (Varicella)."""
    query = "fever, itchy fluid-filled blisters on red base, body ache, generalized itching"
    result = differential_engine.diagnose(query)

    assert result.primary_diagnosis is not None
    assert result.primary_diagnosis.disease_id == "DIS-101"
    assert result.primary_diagnosis.disease_name == "Chickenpox (Varicella)"
    assert result.primary_diagnosis.match_percentage >= 65.0


def test_case_6_mumps_and_conjunctivitis_and_pcos():
    """Additional common Indian diseases DIS-103, DIS-105, DIS-109 must rank #1."""
    mumps = differential_engine.diagnose("painful swelling of cheeks and jawline, pain when chewing, mild fever")
    assert mumps.primary_diagnosis is not None
    assert mumps.primary_diagnosis.disease_id == "DIS-103"

    pink_eye = differential_engine.diagnose("redness in one or both eyes, sticky eye discharge, eyelids stuck together with crusting")
    assert pink_eye.primary_diagnosis is not None
    assert pink_eye.primary_diagnosis.disease_id == "DIS-105"

    pcos = differential_engine.diagnose("irregular periods, excess facial hair, abdominal weight gain, persistent acne")
    assert pcos.primary_diagnosis is not None
    assert pcos.primary_diagnosis.disease_id == "DIS-109"


# ── PART 3: Symptom Normalization & Preprocessing (Tests 7-23) ──

@pytest.mark.parametrize("colloquial_phrase,expected_canonical_id", [
    ("piliya", "jaundice"),
    ("peeli aankhen", "jaundice"),
    ("loose motions", "diarrhea"),
    ("dast", "diarrhea"),
    ("pet kharab", "diarrhea"),
    ("khatti dakar", "acid_reflux"),
    ("pet me jalan", "acid_reflux"),
    ("sir dard", "headache"),
    ("ghutno me dard", "joint_pain"),
    ("chakkar aana", "dizziness"),
    ("lal dhabbe", "petechial_rash"),
    ("dum phoolna", "dyspnea"),
    ("badan dard", "severe_body_ache"),
    ("peshab me jalan", "burning_micturition"),
    ("peshab me khoon", "hematuria"),
])
def test_symptom_normalizer_colloquial_terms(colloquial_phrase, expected_canonical_id):
    res = symptom_normalizer.normalize(colloquial_phrase)
    assert expected_canonical_id in res.extracted_canonical_ids


@pytest.mark.parametrize("typo_text,expected_canonical_id", [
    ("diziness", "dizziness"),
    ("vomting", "vomiting"),
    ("headach", "headache"),
    ("diarhea", "diarrhea"),
])
def test_symptom_normalizer_typo_tolerance(typo_text, expected_canonical_id):
    res = symptom_normalizer.normalize(typo_text)
    assert expected_canonical_id in res.extracted_canonical_ids


def test_symptom_normalizer_negation_detection():
    """Verify that symptoms preceded by negative qualifiers are isolated into negated_symptoms."""
    query = "severe joint pain, morning stiffness, no fever, without cough"
    res = symptom_normalizer.normalize(query)

    assert "joint_pain" in res.extracted_canonical_ids
    assert "morning_stiffness" in res.extracted_canonical_ids
    assert "fever" in res.negated_canonical_ids
    assert "cough" in res.negated_canonical_ids
    assert "fever" not in res.extracted_canonical_ids


# ── PART 4: Comprehensive 100 Disease Characteristic Matching (Tests 24-123) ──
# 100 distinct tests: 1 per disease

@pytest.mark.parametrize("disease", DISEASES_LIST, ids=[d["disease_id"] for d in DISEASES_LIST])
def test_disease_characteristic_symptoms_retrieval(disease):
    """
    For every disease DIS-001 through DIS-100:
    Input its characteristic + common symptoms and verify:
    1. It is ranked in the top differential candidates.
    2. If it is NOT Dengue, Dengue is NOT returned as the primary diagnosis.
    """
    char_symptoms = disease["characteristic_symptoms"]
    common_symptoms = disease.get("common_symptoms", [])[:3]
    query = ", ".join(char_symptoms + common_symptoms)
    result = differential_engine.diagnose(query, top_k=5)

    assert result.primary_diagnosis is not None, f"No diagnosis for {disease['disease_id']}"
    top_5_ids = [d.disease_id for d in result.all_scored[:5]]

    # Target disease must be in top 5
    assert disease["disease_id"] in top_5_ids, (
        f"Disease {disease['disease_id']} ({disease['disease_name']}) not in top 5. "
        f"Got: {[d.disease_name for d in result.all_scored[:5]]}"
    )

    # If this is not Dengue, Dengue must NOT be primary
    if disease["disease_id"] != "DIS-001":
        assert result.primary_diagnosis.disease_id != "DIS-001", (
            f"Dengue was falsely returned as primary for {disease['disease_name']}!"
        )


# ── PART 5: Comprehensive 100 Disease Combination Matching (Tests 124-223) ──
# 100 distinct tests: 1 per disease

@pytest.mark.parametrize("disease", DISEASES_LIST, ids=[f"{d['disease_id']}_combo" for d in DISEASES_LIST])
def test_disease_typical_combination_matching(disease):
    """
    For every disease DIS-001 through DIS-100:
    Input its typical symptom combination and verify positive score and top 5 retention.
    """
    combos = disease.get("typical_symptom_combinations", [])
    if combos and len(combos[0]) >= 2:
        query = ", ".join(combos[0])
    else:
        query = ", ".join(disease["common_symptoms"][:3])

    result = differential_engine.diagnose(query, top_k=5)
    assert result.primary_diagnosis is not None
    top_5_ids = [d.disease_id for d in result.all_scored[:5]]

    assert disease["disease_id"] in top_5_ids, (
        f"Disease {disease['disease_id']} ({disease['disease_name']}) not in top 5 for combo '{query}'. "
        f"Got: {[d.disease_name for d in result.all_scored[:5]]}"
    )


# ── PART 6: API Integration & Response Contract (Tests 224-225) ──

def test_api_submit_endpoint_differential_response_structure(test_client):
    """Verify that POST /api/v1/symptoms/submit returns all differential diagnosis fields."""
    response = test_client.post(
        "/api/v1/symptoms/submit",
        json={"rawText": "Yellowing of skin and eyes, dark urine, pale stools, fatigue and abdominal pain."}
    )
    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "success"
    assert "differentialDiagnoses" in data
    assert len(data["differentialDiagnoses"]) >= 3

    # Primary diagnosis check
    primary = data["primaryDiagnosis"]
    assert primary is not None
    assert primary["diseaseId"] != "DIS-001"
    assert "Hepatitis" in primary["diseaseName"] or "Jaundice" in primary["diseaseName"]
    assert primary["matchPercentage"] >= 70.0

    # Follow-up questions & summary
    assert "followUpQuestions" in data
    assert len(data["followUpQuestions"]) >= 1
    assert "clinicalSummary" in data
    assert len(data["clinicalSummary"]) > 20

    # Remedies must be populated with disease-specific records
    assert len(data["records"]) > 0
    first_record = data["records"][0]
    assert "commonName" in first_record
    assert "sources" in first_record
    assert len(first_record["sources"]) > 0


def test_api_submit_endpoint_gastroenteritis_contract(test_client):
    """Verify gastroenteritis response contract on API."""
    response = test_client.post(
        "/api/v1/symptoms/submit",
        json={"rawText": "Nausea, vomiting, diarrhea and abdominal cramps."}
    )
    assert response.status_code == 200
    data = response.json()

    primary = data["primaryDiagnosis"]
    assert primary is not None
    assert primary["diseaseId"] != "DIS-001"
    assert "Gastroenteritis" in primary["diseaseName"] or "Food Poisoning" in primary["diseaseName"]
    assert len(data["records"]) > 0
