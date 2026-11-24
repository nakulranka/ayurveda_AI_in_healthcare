import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from backend.app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class SafetyWarning(Base):
    __tablename__ = "safety_warnings"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    plant_id = Column(String(36), ForeignKey("medicinal_plants.id"), nullable=False, index=True)
    warning_type = Column(String(50))                   # contraindication/interaction/restriction/red_flag
    severity = Column(String(20), nullable=False)       # high/medium/low/info
    description = Column(Text, nullable=False)
    source_record_id = Column(String(36), ForeignKey("source_records.id"), nullable=True)
    rule_id = Column(String(50))                        # references safety_rules.yaml
    is_documented = Column(Boolean, default=True)
    review_status = Column(String(50), default="unreviewed")
    created_at = Column(DateTime, default=datetime.utcnow)

    plant = relationship("MedicinalPlant", back_populates="safety_warnings")


class Contraindication(Base):
    __tablename__ = "contraindications"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    plant_id = Column(String(36), ForeignKey("medicinal_plants.id"), nullable=False, index=True)
    condition_name = Column(String(200), nullable=False)
    description = Column(Text)
    source_record_id = Column(String(36), ForeignKey("source_records.id"), nullable=True)
    severity = Column(String(20), default="medium")
    created_at = Column(DateTime, default=datetime.utcnow)

    plant = relationship("MedicinalPlant", back_populates="contraindications")
