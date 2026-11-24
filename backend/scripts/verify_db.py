"""Quick verification: health check + list all tables & columns."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.app.database import get_engine, health_check
from sqlalchemy import inspect

print("=== Health Check ===")
print(health_check())

eng = get_engine()
ins = inspect(eng)
tables = sorted(ins.get_table_names())
print(f"\n=== Tables ({len(tables)}) ===")
for t in tables:
    cols = [c["name"] for c in ins.get_columns(t)]
    print(f"  {t}: {cols}")
