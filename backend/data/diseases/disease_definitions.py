"""
Disease Definitions Aggregator:
Aggregates 115 structured diseases prevalent in India across all required clinical categories.
All 115 entries comply with the mandatory 26-field clinical & Ayurvedic schema.
"""

from backend.data.diseases.group_1 import GROUP_1_DISEASES
from backend.data.diseases.group_2 import GROUP_2_DISEASES
from backend.data.diseases.group_3 import GROUP_3_DISEASES
from backend.data.diseases.group_4 import GROUP_4_DISEASES

DISEASES_LIST = GROUP_1_DISEASES + GROUP_2_DISEASES + GROUP_3_DISEASES + GROUP_4_DISEASES

REQUIRED_FIELDS = [
    "disease_id",
    "disease_name",
    "alternative_names",
    "disease_category",
    "description",
    "common_symptoms",
    "less_common_symptoms",
    "characteristic_symptoms",
    "distinguishing_symptoms",
    "possible_causes",
    "risk_factors",
    "typical_symptom_combinations",
    "differential_diagnoses",
    "recommended_diagnostic_tests",
    "emergency_warning_signs",
    "ayurvedic_classification",
    "plant_name",
    "botanical_name",
    "plant_part_used",
    "traditional_preparation_method",
    "documented_traditional_dosage",
    "contraindications",
    "drug_interactions_and_safety",
    "primary_source_references",
    "evidence_quality_and_limitations",
    "ayurvedic_remedies"
]

def validate_all_diseases():
    assert len(DISEASES_LIST) >= 100, f"Expected at least 100 diseases, got {len(DISEASES_LIST)}"
    seen_ids = set()
    seen_names = set()
    for d in DISEASES_LIST:
        did = d["disease_id"]
        dname = d["disease_name"]
        assert did not in seen_ids, f"Duplicate disease_id: {did}"
        seen_ids.add(did)
        assert dname not in seen_names, f"Duplicate disease_name: {dname}"
        seen_names.add(dname)
        for field in REQUIRED_FIELDS:
            assert field in d, f"Missing field '{field}' in {did} ({dname})"
            assert d[field] is not None, f"Field '{field}' is None in {did} ({dname})"
            if isinstance(d[field], (list, str)):
                assert len(d[field]) > 0, f"Field '{field}' is empty in {did} ({dname})"
    return True

if __name__ == "__main__":
    validate_all_diseases()
    print(f"Validated {len(DISEASES_LIST)} diseases across 26 mandatory fields successfully.")
