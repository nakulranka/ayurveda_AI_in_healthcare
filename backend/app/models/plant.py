import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Boolean, ForeignKey, Integer
from sqlalchemy.orm import relationship
from backend.app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class MedicinalPlant(Base):
    __tablename__ = "medicinal_plants"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    common_name = Column(String(200), nullable=False, index=True)
    botanical_name = Column(String(200), index=True)
    sanskrit_name = Column(String(200))
    local_names_json = Column(Text, default="[]")       # JSON array
    plant_family = Column(String(100))
    plant_part = Column(String(100))
    traditional_use_summary = Column(Text)
    source_db = Column(String(50))                      # imppat/ccras/ayush/seed
    external_id = Column(String(200))                   # original source ID
    provenance_hash = Column(String(64))
    ingestion_job_id = Column(String(36), ForeignKey("ingestion_jobs.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    aliases = relationship("PlantAlias", back_populates="plant", cascade="all, delete-orphan")
    indications = relationship("Indication", back_populates="plant", cascade="all, delete-orphan")
    formulations = relationship("Formulation", back_populates="plant", cascade="all, delete-orphan")
    safety_warnings = relationship("SafetyWarning", back_populates="plant", cascade="all, delete-orphan")
    contraindications = relationship("Contraindication", back_populates="plant", cascade="all, delete-orphan")


class PlantAlias(Base):
    __tablename__ = "plant_aliases"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    plant_id = Column(String(36), ForeignKey("medicinal_plants.id"), nullable=False, index=True)
    alias_type = Column(String(50))                     # common/botanical/sanskrit/local
    alias_value = Column(String(300), nullable=False)
    language = Column(String(50))
    source = Column(String(200))

    plant = relationship("MedicinalPlant", back_populates="aliases")
