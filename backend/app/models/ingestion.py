import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, ForeignKey
from backend.app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class IngestionJob(Base):
    __tablename__ = "ingestion_jobs"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    source_db = Column(String(50), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    status = Column(String(20), default="running")      # running/completed/failed/partial
    records_processed = Column(Integer, default=0)
    records_created = Column(Integer, default=0)
    records_updated = Column(Integer, default=0)
    records_skipped = Column(Integer, default=0)
    error_log_json = Column(Text, default="[]")
    run_by = Column(String(100), default="system")


class EvaluationRecord(Base):
    __tablename__ = "evaluation_records"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    eval_date = Column(DateTime, default=datetime.utcnow)
    retrieval_method = Column(String(20))               # bm25/semantic/hybrid/rag
    precision_at_k = Column(String(20))
    recall_at_k = Column(String(20))
    mrr = Column(String(20))
    source_attribution_accuracy = Column(String(20))
    quantity_fidelity = Column(String(20))
    unsupported_claim_rate = Column(String(20))
    eval_dataset_version = Column(String(50))
    notes = Column(Text)
