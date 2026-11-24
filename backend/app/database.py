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
