import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from backend.app.database import get_session_factory
from backend.app.ingestion.seed_ingestor import SeedIngestor
from backend.scripts.build_index import build_all_indexes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AddPapaya")

PAPAYA_RECORD = {
    "id": "AYUR-061",
    "common_name": "Papaya Leaf",
    "botanical_name": "Carica papaya",
    "sanskrit_name": "Erandakarkati",
    "plant_family": "Caricaceae",
    "plant_part": "Fresh Leaf",
    "indications": [
        "fever",
        "high fever",
        "dengue",
        "low platelet count",
        "thrombocytopenia",
        "body pain",
        "dizziness",
        "weakness",
        "red spots",
        "red spots on the back",
        "rash",
    ],
    "traditional_use": "Traditionally categorized as Erandakarkati (Pitta-Kapha febrifuge). Extensively documented in CCRAS and AYUSH clinical research advisories as supportive adjuvant care in acute arboviral febrile illnesses (such as Dengue) for sustaining peripheral platelet counts and relieving febrile fatigue.",
    "preparation_method": "Fresh young leaf juice (Swarasa) extracted without veins, diluted with water or honey. Administered 10-20 mL twice daily alongside standard medical hydration.",
    "quantity": {
        "value": "10-20",
        "unit": "ml",
        "source": "CCRAS Clinical Research Protocol on Carica papaya leaf extract in Dengue; AYUSH Portal",
        "is_from_source": True,
        "has_conflict": False,
        "conflicting_sources": [],
    },
    "contraindications": [
        "Pregnancy: Avoid medicinal high doses of raw unripe papaya preparations due to potential uterine spasmogenic activity.",
        "Known latex allergy or Caricaceae family hypersensitivity.",
    ],
    "safety_notes": "Adjunctive supportive care only. Must NOT substitute for emergency medical care, IV hydration, or daily clinical platelet monitoring in suspected Dengue.",
    "evidence_type": "clinical_trial_and_traditional_text",
    "references": [
        {
            "title": "CCRAS Clinical Guidelines for Management of Dengue and Vector-borne Fevers",
            "organization": "Central Council for Research in Ayurvedic Sciences (CCRAS)",
            "url": "https://ccras.nic.in/",
        },
        {
            "title": "AYUSH Clinical Research Monograph: Carica papaya leaf in Thrombocytopenia",
            "organization": "Ministry of AYUSH",
            "url": "https://ayushportal.nic.in/",
        },
    ],
}

def main():
    seed_path = Path("backend/data/raw/ayurveda_seed_data.json")
    with open(seed_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    existing_ids = {r["id"] for r in data["records"]}
    if "AYUR-061" not in existing_ids:
        data["records"].append(PAPAYA_RECORD)
        with open(seed_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info("Added Papaya Leaf (AYUR-061) to ayurveda_seed_data.json")
    else:
        logger.info("AYUR-061 already present in seed data.")

    # Ingest into SQLite database
    SessionFactory = get_session_factory()
    db = SessionFactory()
    try:
        ingestor = SeedIngestor()
        res = ingestor.ingest(str(seed_path), db)
        logger.info("Ingestion result: %s", res)
    finally:
        db.close()

    # Rebuild FAISS & BM25 indexes
    logger.info("Rebuilding indexes...")
    build_all_indexes()
    logger.info("Successfully added Papaya Leaf and rebuilt indexes!")

if __name__ == "__main__":
    main()
