"""
Database models and session management for AyurVidya backend.
Uses SQLAlchemy with SQLite (supports both file-based and in-memory).
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    create_engine,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session

Base = declarative_base()


# ---------------------------------------------------------------------------
# ORM Models
# ---------------------------------------------------------------------------

class SourceDocument(Base):
    """Represents a source document / database entry that was ingested."""
    __tablename__ = "source_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    record_id = Column(String(100), unique=True, nullable=False)
    source_title = Column(String(500), nullable=False)
    source_organization = Column(String(500), nullable=True)
    source_url = Column(String(1000), nullable=True)
    source_type = Column(String(100), nullable=True)
    evidence_category = Column(String(200), nullable=True)
    provenance_hash = Column(String(64), nullable=False)  # SHA-256 of content
    created_at = Column(DateTime, default=datetime.utcnow)

    plants = relationship("PlantRecord", back_populates="source_document")


class PlantRecord(Base):
    """Represents an Ayurvedic plant/remedy knowledge record."""
    __tablename__ = "plant_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    record_id = Column(String(100), unique=True, nullable=False)
    common_name = Column(String(300), nullable=False)
    botanical_name = Column(String(300), nullable=True)
    sanskrit_name = Column(String(300), nullable=True)
    plant_part = Column(String(100), nullable=True)
    traditional_use = Column(Text, nullable=True)
    preparation_method = Column(Text, nullable=True)

    # Quantity fields
    quantity_value = Column(String(300), nullable=True)
    quantity_unit = Column(String(100), nullable=True)
    quantity_is_from_source = Column(Boolean, default=False, nullable=False)
    quantity_has_conflict = Column(Boolean, default=False, nullable=False)
    quantity_conflicting_sources = Column(Text, nullable=True)  # JSON list
    quantity_conflict_details = Column(Text, nullable=True)

    # Symptom tags for retrieval
    symptom_tags = Column(Text, nullable=True)  # JSON list

    # Safety
    safety_findings = Column(Text, nullable=True)  # JSON

    # Provenance
    source_document_id = Column(Integer, ForeignKey("source_documents.id"), nullable=True)
    provenance_hash = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    source_document = relationship("SourceDocument", back_populates="plants")

    def to_dict(self) -> dict:
        return {
            "id": self.record_id,
            "commonName": self.common_name,
            "botanicalName": self.botanical_name,
            "sanskritName": self.sanskrit_name,
            "plantPart": self.plant_part,
            "traditionalUse": self.traditional_use,
            "preparationMethod": self.preparation_method,
            "quantity": {
                "value": self.quantity_value,
                "unit": self.quantity_unit,
                "isFromSource": self.quantity_is_from_source,
                "hasConflict": self.quantity_has_conflict,
                "conflictingSources": json.loads(self.quantity_conflicting_sources or "[]"),
                "conflictDetails": self.quantity_conflict_details,
            },
            "symptomTags": json.loads(self.symptom_tags or "[]"),
            "safetyFindings": json.loads(self.safety_findings or "[]"),
        }


# ---------------------------------------------------------------------------
# Engine / Session factories
# ---------------------------------------------------------------------------

def create_db_engine(url: str = "sqlite:///./ayurvidya.db", **kwargs):
    """Create a SQLAlchemy engine. For SQLite in-memory use url='sqlite://'."""
    connect_args = {}
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    return create_engine(url, connect_args=connect_args, **kwargs)


def create_session_factory(engine) -> sessionmaker:
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db(engine) -> None:
    """Create all tables."""
    Base.metadata.create_all(bind=engine)


def compute_provenance_hash(data: dict) -> str:
    """Compute a stable SHA-256 hash of a dict (for idempotent ingestion)."""
    serialized = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()
