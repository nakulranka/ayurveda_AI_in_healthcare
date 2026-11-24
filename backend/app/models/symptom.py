import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Float, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from backend.app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class Symptom(Base):
    __tablename__ = "symptoms"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    label = Column(String(200), nullable=False, unique=True, index=True)
    synonyms_json = Column(Text, default="[]")          # JSON array of synonyms
    source_ontology = Column(String(50))                # MeSH/SNOMED/custom
    created_at = Column(DateTime, default=datetime.utcnow)

    indications = relationship("Indication", back_populates="symptom")


class Indication(Base):
    __tablename__ = "indications"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    plant_id = Column(String(36), ForeignKey("medicinal_plants.id"), nullable=False, index=True)
    symptom_id = Column(String(36), ForeignKey("symptoms.id"), nullable=True, index=True)
    indication_text = Column(Text, nullable=False)
    traditional_or_clinical = Column(String(20), default="traditional")  # traditional/clinical
    evidence_grade = Column(String(5), default="traditional")            # A/B/C/traditional
    source_record_id = Column(String(36), ForeignKey("source_records.id"), nullable=True)
    confidence_note = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    plant = relationship("MedicinalPlant", back_populates="indications")
    symptom = relationship("Symptom", back_populates="indications")
