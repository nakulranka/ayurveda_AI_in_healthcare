"""
AyurVidya Backend Application.

Main FastAPI entrypoint connecting routers, middlewares, database lifecycle,
and retrieval indexes.
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.config import settings
from backend.app.database import init_db
from backend.app.dependencies import get_retrieval_service
from backend.app.middleware.rate_limit import RateLimitMiddleware
from backend.app.middleware.request_id import RequestIdMiddleware
from backend.app.routers import admin, health, records, research, search, symptoms

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
logger = logging.getLogger("AyurVidya")

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup and shutdown lifecycle management."""
    logger.info("Initializing AyurVidya database schema...")
    init_db()

    logger.info("Warming retrieval indexes...")
    retrieval_svc = get_retrieval_service()
    retrieval_svc._ensure_loaded()
    # Preload embedding model weights into memory at startup to prevent cold-start request timeouts
    if hasattr(retrieval_svc, "faiss_service") and hasattr(retrieval_svc.faiss_service, "embedding_service"):
        logger.info("Pre-warming HuggingFace embedding model weights into RAM...")
        retrieval_svc.faiss_service.embedding_service._init_model()
    logger.info("AyurVidya Backend is ready to accept requests.")
    yield
    logger.info("Shutting down AyurVidya Backend.")

app = FastAPI(
    title="AyurVidya API",
    description="Evidence-Grounded AI for Symptom-Based Ayurvedic Knowledge Retrieval & RAG Prototype",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Cross-Origin Resource Sharing (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permits frontend web client from localhost:8080 or file server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Middlewares
app.add_middleware(RequestIdMiddleware)
app.add_middleware(
    RateLimitMiddleware,
    max_requests=settings.RATE_LIMIT_PER_MINUTE * 2,
    window_seconds=60,
    exempt_paths=["/health", "/docs", "/openapi.json", "/redoc"],
)

# Register Routers
app.include_router(health.router)
app.include_router(symptoms.router)
app.include_router(search.router)
app.include_router(records.router)
app.include_router(research.router)
app.include_router(admin.router)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    req_id = getattr(request.state, "request_id", "unknown")
    logger.error("Unhandled exception [%s]: %s", req_id, exc, exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "requestId": req_id,
            "status": "error",
            "errorMessage": "An internal server error occurred. Please try again later.",
        },
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
