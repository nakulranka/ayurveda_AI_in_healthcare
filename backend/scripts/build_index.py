"""
Index Builder Script for AyurVidya.

Extracts all records from the database and constructs:
1. Dense vector FAISS index (`backend/data/indexes/ayurveda.index`)
2. Inverted index BM25 corpus (`backend/data/indexes/bm25_corpus.json`)
"""
from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from backend.app.database import get_session_factory
from backend.app.models.plant import MedicinalPlant
from backend.app.services.bm25_service import BM25Service
from backend.app.services.embedding_service import EmbeddingService
from backend.app.services.faiss_service import FAISSService

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("IndexBuilder")

def load_records_from_db():
    SessionFactory = get_session_factory()
    db = SessionFactory()
    try:
        plants = db.query(MedicinalPlant).all()
        logger.info("Fetched %d plants from database.", len(plants))

        formatted_records = []
        for p in plants:
            indications_list = [ind.indication_text for ind in p.indications]
            safety_list = [
                {
                    "severity": sw.severity,
                    "category": sw.warning_type,
                    "description": sw.description,
                    "sourceAttribution": "Ayurvedic Pharmacopoeia of India / CCRAS Monograph",
                }
                for sw in p.safety_warnings
            ]
            for c in p.contraindications:
                safety_list.append({
                    "severity": c.severity,
                    "category": "Contraindication",
                    "description": f"Contraindicated in {c.condition_name}: {c.description}",
                    "sourceAttribution": "CCRAS / API Classical Record",
                })

            form = p.formulations[0] if p.formulations else None
            prep_instruction = form.preparation_steps[0].instruction if form and form.preparation_steps else None
            ing = form.ingredients[0] if form and form.ingredients else None
            qty = None
            if ing and ing.quantity_value:
                qty = {
                    "value": ing.quantity_value,
                    "unit": ing.quantity_unit,
                    "isFromSource": True,
                    "hasConflict": ing.quantity_has_conflict,
                    "conflictingSources": [],
                    "conflictDetails": None,
                }

            sources = [
                {
                    "sourceTitle": "Ayurvedic Pharmacopoeia of India / CCRAS Monographs",
                    "sourceOrganization": "Ministry of AYUSH, Govt of India",
                    "sourceUrl": "https://ayushportal.nic.in/",
                    "recordId": p.external_id or p.id,
                    "supportingExcerpt": p.traditional_use_summary,
                    "evidenceCategory": "Traditional Text & Pharmacological",
                    "sourceType": "Official Monograph",
                }
            ]

            rec = {
                "id": p.id,
                "commonName": p.common_name,
                "botanicalName": p.botanical_name,
                "sanskritName": p.sanskrit_name,
                "plantPart": p.plant_part,
                "traditionalUse": p.traditional_use_summary,
                "preparationMethod": prep_instruction,
                "quantity": qty,
                "sources": sources,
                "safetyFindings": safety_list,
                "indications": indications_list,
                "missingFields": {
                    "quantity": qty is None,
                    "preparation": prep_instruction is None,
                },
            }
            formatted_records.append(rec)

        return formatted_records
    finally:
        db.close()

def build_all_indexes():
    records = load_records_from_db()
    if not records:
        logger.warning("No records found in database. Ingest seed data first via run_ingestion.py")
        return

    logger.info("Initializing Embedding Service & FAISS...")
    emb_service = EmbeddingService()
    faiss_service = FAISSService(embedding_service=emb_service)
    faiss_service.build_index(records)

    logger.info("Initializing BM25 Service...")
    bm25_service = BM25Service()
    bm25_service.build_index(records)

    logger.info("Index build complete! Persistent indexes created in backend/data/indexes/")

if __name__ == "__main__":
    build_all_indexes()
