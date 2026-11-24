"""
Seed Ingestor for AyurVidya.

Ingests curated seed dataset into SQLAlchemy normalized schema.
Completely idempotent: checks provenance_hash to avoid duplicating records.
"""
from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from backend.app.ingestion.base_ingestor import BaseIngestor
from backend.app.ingestion.normalize import (
    compute_provenance_hash,
    normalize_botanical_name,
    normalize_common_name,
    normalize_unit,
)
from backend.app.models.evidence import EvidenceClassification
from backend.app.models.formulation import Formulation, FormulationIngredient, PreparationStep
from backend.app.models.plant import MedicinalPlant, PlantAlias
from backend.app.models.safety import Contraindication, SafetyWarning
from backend.app.models.source import SourceDocument, SourceRecord
from backend.app.models.symptom import Indication, Symptom

logger = logging.getLogger(__name__)

class SeedIngestor(BaseIngestor):
    def __init__(self):
        super().__init__(source_name="seed")

    def ingest(self, file_path: str, db: Session) -> Dict[str, Any]:
        p = Path(file_path)
        if not p.exists():
            raise FileNotFoundError(f"Seed file not found at {file_path}")

        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)

        records_data = data.get("records", [])
        metadata = data.get("metadata", {})

        # Ensure SourceDocument exists
        doc_title = "Ayurvedic Pharmacopoeia & CCRAS Curated Knowledge Base"
        source_doc = db.query(SourceDocument).filter_by(source_db="seed", title=doc_title).first()
        if not source_doc:
            source_doc = SourceDocument(
                id=str(uuid.uuid4()),
                title=doc_title,
                organization="Ministry of AYUSH / CCRAS / IMPPAT 2.0",
                source_db="seed",
                url="https://ayushportal.nic.in/",
                access_date=datetime.utcnow().strftime("%Y-%m-%d"),
                dataset_version=metadata.get("version", "1.0"),
                license_info=metadata.get("license", "Academic Research"),
                raw_file_path=str(p),
                record_count=len(records_data),
                ingestion_status="in_progress",
            )
            db.add(source_doc)
            db.flush()

        metrics = {"processed": 0, "created": 0, "updated": 0, "skipped": 0, "errors": []}

        for rec in records_data:
            metrics["processed"] += 1
            prov_hash = compute_provenance_hash(rec)

            # Check if plant already exists by external_id
            existing_plant = db.query(MedicinalPlant).filter_by(external_id=rec["id"]).first()

            if existing_plant and existing_plant.provenance_hash == prov_hash:
                metrics["skipped"] += 1
                continue

            botanical = normalize_botanical_name(rec.get("botanical_name"))
            common = normalize_common_name(rec.get("common_name"))
            sanskrit = rec.get("sanskrit_name")

            if existing_plant:
                plant = existing_plant
                plant.common_name = common
                plant.botanical_name = botanical
                plant.sanskrit_name = sanskrit
                plant.plant_family = rec.get("plant_family")
                plant.plant_part = rec.get("plant_part")
                plant.traditional_use_summary = rec.get("traditional_use")
                plant.provenance_hash = prov_hash
                plant.updated_at = datetime.utcnow()
                metrics["updated"] += 1
            else:
                plant = MedicinalPlant(
                    id=str(uuid.uuid4()),
                    common_name=common,
                    botanical_name=botanical,
                    sanskrit_name=sanskrit,
                    plant_family=rec.get("plant_family"),
                    plant_part=rec.get("plant_part"),
                    traditional_use_summary=rec.get("traditional_use"),
                    source_db="seed",
                    external_id=rec["id"],
                    provenance_hash=prov_hash,
                )
                db.add(plant)
                metrics["created"] += 1

            db.flush()

            # Create or update SourceRecord
            src_rec = db.query(SourceRecord).filter_by(source_doc_id=source_doc.id, external_record_id=rec["id"]).first()
            if not src_rec:
                src_rec = SourceRecord(
                    id=str(uuid.uuid4()),
                    source_doc_id=source_doc.id,
                    external_record_id=rec["id"],
                    record_type="plant_monograph",
                    raw_content_json=json.dumps(rec, ensure_ascii=False),
                    provenance_hash=prov_hash,
                )
                db.add(src_rec)
                db.flush()

            # Indications & Symptoms
            for ind_text in rec.get("indications", []):
                norm_label = ind_text.strip().lower()
                symptom = db.query(Symptom).filter_by(label=norm_label).first()
                if not symptom:
                    symptom = Symptom(id=str(uuid.uuid4()), label=norm_label, source_ontology="custom")
                    db.add(symptom)
                    db.flush()

                existing_ind = db.query(Indication).filter_by(plant_id=plant.id, symptom_id=symptom.id).first()
                if not existing_ind:
                    ind = Indication(
                        id=str(uuid.uuid4()),
                        plant_id=plant.id,
                        symptom_id=symptom.id,
                        indication_text=ind_text,
                        traditional_or_clinical="traditional",
                        evidence_grade="A" if "clinical" in rec.get("evidence_type", "") else "traditional",
                        source_record_id=src_rec.id,
                    )
                    db.add(ind)

            # Formulation & Preparation
            prep_method = rec.get("preparation_method")
            qty_data = rec.get("quantity") or {}
            qty_val = qty_data.get("value")
            qty_unit = normalize_unit(qty_data.get("unit"))

            existing_form = db.query(Formulation).filter_by(plant_id=plant.id).first()
            if not existing_form and prep_method:
                formulation = Formulation(
                    id=str(uuid.uuid4()),
                    plant_id=plant.id,
                    name=f"{common} Traditional Preparation",
                    formulation_type="traditional",
                    source_record_id=src_rec.id,
                )
                db.add(formulation)
                db.flush()

                ingredient = FormulationIngredient(
                    id=str(uuid.uuid4()),
                    formulation_id=formulation.id,
                    ingredient_name=common,
                    botanical_name=botanical,
                    plant_part=plant.plant_part,
                    quantity_value=qty_val,
                    quantity_unit=qty_unit,
                    quantity_source_id=src_rec.id,
                    is_primary_ingredient=True,
                )
                db.add(ingredient)

                step = PreparationStep(
                    id=str(uuid.uuid4()),
                    formulation_id=formulation.id,
                    step_number=1,
                    instruction=prep_method,
                    source_record_id=src_rec.id,
                )
                db.add(step)

            # Safety Warnings & Contraindications
            for c_text in rec.get("contraindications", []):
                existing_c = db.query(Contraindication).filter_by(plant_id=plant.id, description=c_text).first()
                if not existing_c:
                    contra = Contraindication(
                        id=str(uuid.uuid4()),
                        plant_id=plant.id,
                        condition_name="General Clinical Caution",
                        description=c_text,
                        source_record_id=src_rec.id,
                        severity="high" if any(k in c_text.lower() for k in ["pregnancy", "toxic", "contraindicated", "strict"]) else "medium",
                    )
                    db.add(contra)

            safety_notes = rec.get("safety_notes")
            if safety_notes:
                existing_sw = db.query(SafetyWarning).filter_by(plant_id=plant.id, description=safety_notes).first()
                if not existing_sw:
                    sw = SafetyWarning(
                        id=str(uuid.uuid4()),
                        plant_id=plant.id,
                        warning_type="advisory",
                        severity="low",
                        description=safety_notes,
                        source_record_id=src_rec.id,
                        is_documented=True,
                        review_status="reviewed",
                    )
                    db.add(sw)

            # Evidence Classification
            ev_class = db.query(EvidenceClassification).filter_by(source_record_id=src_rec.id).first()
            if not ev_class:
                ev_class = EvidenceClassification(
                    id=str(uuid.uuid4()),
                    source_record_id=src_rec.id,
                    evidence_type=rec.get("evidence_type", "traditional_text"),
                    evidence_grade="A" if "clinical" in rec.get("evidence_type", "") else "traditional",
                    is_peer_reviewed="clinical" in rec.get("evidence_type", ""),
                )
                db.add(ev_class)

        source_doc.ingestion_status = "completed"
        db.commit()
        logger.info(
            "Seed ingestion complete: %d processed, %d created, %d updated, %d skipped",
            metrics["processed"],
            metrics["created"],
            metrics["updated"],
            metrics["skipped"],
        )
        return metrics
