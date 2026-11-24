"""
AyurVidya Backend Infrastructure Setup Script
Creates all core infrastructure files for the FastAPI backend.
"""

import os
import sys
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

# ─────────────────────────────────────────────
# 1. DIRECTORY STRUCTURE
# ─────────────────────────────────────────────
DIRS = [
    "backend",
    "backend/app",
    "backend/app/models",
    "backend/app/schemas",
    "backend/app/services",
    "backend/app/routers",
    "backend/app/middleware",
    "backend/app/ingestion",
    "backend/data/raw",
    "backend/data/processed",
    "backend/data/indexes",
    "backend/safety_rules",
    "backend/evaluation",
    "backend/evaluation/results",
    "backend/tests",
    "backend/scripts",
    "backend/alembic",
]

# ─────────────────────────────────────────────
# 2. FILE CONTENTS
# ─────────────────────────────────────────────
FILES = {}

# --- backend/__init__.py ---
FILES["backend/__init__.py"] = ""

# --- backend/app/__init__.py ---
FILES["backend/app/__init__.py"] = ""

# --- backend/app/config.py ---
FILES["backend/app/config.py"] = '''\
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import List
import os

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DATABASE_URL: str = "sqlite:///./ayurvidya.db"
    GROQ_API_KEY: str = ""
    LLM_MODEL: str = "llama-3.1-8b-instant"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    FAISS_INDEX_PATH: str = "backend/data/indexes"
    DATA_DIR: str = "backend/data"
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: List[str] = ["http://localhost:8080", "http://127.0.0.1:8080", "http://localhost:3000"]
    MAX_RESULTS: int = 20
    RATE_LIMIT_PER_MINUTE: int = 30
    ADMIN_TOKEN: str = "changeme-admin-token"
    APP_VERSION: str = "1.0.0"
    EMBEDDING_DIM: int = 384
    EMBEDDING_BATCH_SIZE: int = 32

settings = Settings()
'''

# --- backend/app/database.py ---
FILES["backend/app/database.py"] = '''\
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

logger = logging.getLogger(__name__)

Base = declarative_base()

_engine = None
_SessionLocal = None


def get_engine():
    global _engine
    if _engine is None:
        from backend.app.config import settings
        db_url = settings.DATABASE_URL
        if db_url.startswith("sqlite"):
            _engine = create_engine(db_url, connect_args={"check_same_thread": False})
        else:
            _engine = create_engine(
                db_url, pool_pre_ping=True, pool_size=5, max_overflow=10
            )
        logger.info(f"Database engine created: {db_url[:50]}")
    return _engine


def get_session_factory():
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=get_engine()
        )
    return _SessionLocal


def get_db():
    SessionLocal = get_session_factory()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from backend.app.models import Base as ModelBase
    engine = get_engine()
    ModelBase.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified")


def health_check() -> dict:
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "url": str(engine.url)[:40]}
    except Exception as e:
        return {"status": "error", "error": str(e)}
'''

# --- backend/app/models/__init__.py ---
FILES["backend/app/models/__init__.py"] = '''\
from backend.app.database import Base
from backend.app.models.plant import MedicinalPlant, PlantAlias
from backend.app.models.symptom import Symptom, Indication
from backend.app.models.formulation import Formulation, FormulationIngredient, PreparationStep
from backend.app.models.safety import SafetyWarning, Contraindication
from backend.app.models.source import SourceDocument, SourceRecord
from backend.app.models.evidence import EvidenceClassification
from backend.app.models.ingestion import IngestionJob, EvaluationRecord

__all__ = [
    "Base", "MedicinalPlant", "PlantAlias", "Symptom", "Indication",
    "Formulation", "FormulationIngredient", "PreparationStep",
    "SafetyWarning", "Contraindication", "SourceDocument", "SourceRecord",
    "EvidenceClassification", "IngestionJob", "EvaluationRecord"
]
'''

# --- backend/app/models/plant.py ---
FILES["backend/app/models/plant.py"] = '''\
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
'''

# --- backend/app/models/symptom.py ---
FILES["backend/app/models/symptom.py"] = '''\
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
'''

# --- backend/app/models/formulation.py ---
FILES["backend/app/models/formulation.py"] = '''\
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Float, ForeignKey, Boolean, Integer
from sqlalchemy.orm import relationship
from backend.app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class Formulation(Base):
    __tablename__ = "formulations"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    plant_id = Column(String(36), ForeignKey("medicinal_plants.id"), nullable=False, index=True)
    name = Column(String(300))
    formulation_type = Column(String(100))              # decoction/powder/paste/oil/etc
    administration_route = Column(String(100))
    source_record_id = Column(String(36), ForeignKey("source_records.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    plant = relationship("MedicinalPlant", back_populates="formulations")
    ingredients = relationship("FormulationIngredient", back_populates="formulation", cascade="all, delete-orphan")
    preparation_steps = relationship("PreparationStep", back_populates="formulation", cascade="all, delete-orphan")


class FormulationIngredient(Base):
    __tablename__ = "formulation_ingredients"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    formulation_id = Column(String(36), ForeignKey("formulations.id"), nullable=False, index=True)
    ingredient_name = Column(String(300), nullable=False)
    botanical_name = Column(String(300))
    plant_part = Column(String(100))
    quantity_value = Column(String(50))                 # nullable if not documented
    quantity_unit = Column(String(50))                  # nullable if not documented
    quantity_source_id = Column(String(36), ForeignKey("source_records.id"), nullable=True)
    quantity_has_conflict = Column(Boolean, default=False)
    quantity_conflict_sources_json = Column(Text, default="[]")
    is_primary_ingredient = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    formulation = relationship("Formulation", back_populates="ingredients")


class PreparationStep(Base):
    __tablename__ = "preparation_steps"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    formulation_id = Column(String(36), ForeignKey("formulations.id"), nullable=False, index=True)
    step_number = Column(Integer, nullable=False)
    instruction = Column(Text, nullable=False)
    source_record_id = Column(String(36), ForeignKey("source_records.id"), nullable=True)

    formulation = relationship("Formulation", back_populates="preparation_steps")
'''

# --- backend/app/models/safety.py ---
FILES["backend/app/models/safety.py"] = '''\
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
'''

# --- backend/app/models/source.py ---
FILES["backend/app/models/source.py"] = '''\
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
'''

# --- backend/app/models/evidence.py ---
FILES["backend/app/models/evidence.py"] = '''\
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
'''

# --- backend/app/models/ingestion.py ---
FILES["backend/app/models/ingestion.py"] = '''\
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
'''

# --- backend/alembic_init.py ---
FILES["backend/alembic_init.py"] = '''\
"""
Standalone DB initialisation script.
Run from project root:
    python backend/alembic_init.py
"""
import sys
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from backend.app.database import init_db

if __name__ == "__main__":
    logging.info("Initialising database …")
    init_db()
    logging.info("Done — all tables created/verified.")
'''

# --- backend/.env.example ---
FILES["backend/.env.example"] = '''\
DATABASE_URL=sqlite:///./ayurvidya.db
GROQ_API_KEY=your_groq_api_key_here
LLM_MODEL=llama-3.1-8b-instant
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
FAISS_INDEX_PATH=backend/data/indexes
DATA_DIR=backend/data
LOG_LEVEL=INFO
CORS_ORIGINS=["http://localhost:8080"]
MAX_RESULTS=20
RATE_LIMIT_PER_MINUTE=30
ADMIN_TOKEN=changeme-admin-token
'''

# --- backend/requirements.txt ---
FILES["backend/requirements.txt"] = '''\
fastapi==0.141.1
uvicorn==0.53.0
pydantic==2.13.5
pydantic-settings==2.15.0
sqlalchemy==1.4.52
psycopg2-binary==2.9.13
faiss-cpu==1.16.0
rank-bm25==0.2.2
transformers>=4.0.0
torch>=2.0.0
numpy>=1.24.0
pandas>=2.0.0
PyPDF2>=3.0.0
openpyxl>=3.0.0
requests>=2.28.0
python-dotenv>=1.0.0
groq>=0.4.0
aiohttp>=3.8.0
python-multipart>=0.0.6
PyYAML>=6.0
pytest>=7.0.0
pytest-asyncio>=0.21.0
httpx>=0.24.0
beautifulsoup4>=4.12.0
'''

# ─────────────────────────────────────────────
# 3. EXECUTE
# ─────────────────────────────────────────────

created = []
errors  = []

def abs_path(rel):
    return os.path.join(PROJECT_ROOT, rel.replace("/", os.sep))

# 3a. Create directories
print("\n── Creating directories ──")
for d in DIRS:
    p = abs_path(d)
    try:
        os.makedirs(p, exist_ok=True)
        print(f"  [DIR]  {d}")
    except Exception as e:
        errors.append(f"mkdir {d}: {e}")
        print(f"  [ERR]  {d} → {e}")

# 3b. Write files
print("\n── Writing files ──")
for rel_path, content in FILES.items():
    full_path = abs_path(rel_path)
    try:
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        created.append(rel_path)
        print(f"  [OK]   {rel_path}")
    except Exception as e:
        errors.append(f"write {rel_path}: {e}")
        print(f"  [ERR]  {rel_path} → {e}")

# 3c. Init DB
print("\n── Initialising database ──")
sys.path.insert(0, PROJECT_ROOT)
try:
    from backend.app.database import init_db
    init_db()
    print("  [OK]   DB tables created/verified")
    created.append("ayurvidya.db  (SQLite)")
except Exception as e:
    errors.append(f"init_db: {e}")
    print(f"  [ERR]  init_db → {e}")

# 3d. Summary
print("\n══════════════════════════════════════════")
result = {
    "status": "complete" if not errors else "partial",
    "files_created": created,
    "errors": errors,
}
print(json.dumps(result, indent=2))
