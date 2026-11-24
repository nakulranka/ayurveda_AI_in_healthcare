import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from backend.app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class SourceDocument(Base):
    __tablename__ = "source_documents"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    title = Column(String(500), nullable=False)
    organization = Column(String(200))
    source_db = Column(String(50), index=True)          # imppat/ccras/ayush/supplementary/seed
    url = Column(Text)
    access_date = Column(String(20))
    dataset_version = Column(String(50))
    license_info = Column(Text)
    raw_file_path = Column(Text)
    record_count = Column(Integer, default=0)
    ingestion_status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)

    records = relationship("SourceRecord", back_populates="source_document", cascade="all, delete-orphan")


class SourceRecord(Base):
    __tablename__ = "source_records"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    source_doc_id = Column(String(36), ForeignKey("source_documents.id"), nullable=False, index=True)
    external_record_id = Column(String(200))
    record_type = Column(String(50))
    raw_content_json = Column(Text)
    normalized_content_json = Column(Text)
    provenance_hash = Column(String(64), index=True)
    ingestion_job_id = Column(String(36), ForeignKey("ingestion_jobs.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    source_document = relationship("SourceDocument", back_populates="records")
