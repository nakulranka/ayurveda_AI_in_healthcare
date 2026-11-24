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
