#!/usr/bin/env python
"""
Quick-start script for AyurVidya Backend.
Starts the Uvicorn ASGI server on http://localhost:8000.
"""
import os
import sys
from pathlib import Path

# Ensure project root is on sys.path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

if __name__ == "__main__":
    import uvicorn
    print("\n" + "=" * 60)
    print("🌿 Starting AyurVidya FastAPI Backend...")
    print("API Documentation: http://localhost:8000/docs")
    print("Health Status:     http://localhost:8000/health")
    print("=" * 60 + "\n")
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
