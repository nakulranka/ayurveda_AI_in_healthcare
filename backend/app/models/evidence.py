import uuid
from sqlalchemy import Column, String, Text, Boolean, Integer, ForeignKey
from backend.app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class EvidenceClassification(Base):
    __tablename__ = "evidence_classifications"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    source_record_id = Column(String(36), ForeignKey("source_records.id"), nullable=False, index=True)
    evidence_type = Column(String(50))   # traditional_text/ethnobotanical/pharmacological/clinical_study/review
    evidence_grade = Column(String(5))   # A/B/C/traditional
    clinical_validation_note = Column(Text)
    is_peer_reviewed = Column(Boolean, default=False)
    year = Column(Integer)
    doi = Column(String(200))
