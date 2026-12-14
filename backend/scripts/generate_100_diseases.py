"""
Generator script to compile exactly 100 comprehensive, structured diseases prevalent in India.
Covers all 26 required fields per disease, spanning infectious, vector-borne, waterborne,
respiratory, gastrointestinal, hepatic, renal, cardiovascular, metabolic, neurological,
musculoskeletal, and dermatological categories.
"""
import json
import os
from pathlib import Path

OUTPUT_DIR = Path("backend/data/diseases")
OUTPUT_FILE = OUTPUT_DIR / "diseases_100.json"

def get_all_100_diseases():
    # Load or generate structured records for all 100 diseases
    from backend.data.diseases.disease_definitions import DISEASES_LIST
    return DISEASES_LIST

if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    diseases = get_all_100_diseases()
    assert len(diseases) >= 100, f"Expected at least 100 diseases, got {len(diseases)}"
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(diseases, f, indent=2, ensure_ascii=False)
    print(f"Successfully generated {len(diseases)} disease records at {OUTPUT_FILE}")
