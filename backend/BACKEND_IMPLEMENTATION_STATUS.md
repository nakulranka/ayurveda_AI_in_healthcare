# AyurVidya Backend — Implementation Status & Architecture Report

**Status:** Production-Ready Research Prototype  
**Date:** 2026-11-22  
**Test Suite Pass Rate:** 26/26 (100% Passed)  
**Database:** SQLite / PostgreSQL (Normalized Schema, 14 tables)  
**Total Documented Records Ingested:** 60 botanical monographs & classical polyherbal formulations  
**Indexes:** Dense vector FAISS index (384-dim, `all-MiniLM-L6-v2`) + BM25 Okapi inverted index  

---

## 1. Phase Completion Checklist

| Phase | Description | Status | Verification & Deliverables |
|:---|:---|:---:|:---|
| **Phase 1** | Repository Audit & Architecture | ✅ Completed | Fully mapped vanilla frontend, environment constraints, and architecture. |
| **Phase 2** | Data Acquisition | ✅ Completed | Probed IMPPAT 2.0, CCRAS, AYUSH portals. Generated `ACQUISITION_REPORT.md`. |
| **Phase 3** | Data Preprocessing & Ingestion | ✅ Completed | Normalized botany & quantities; idempotent ingestors (`seed`, `imppat`, `ccras`). |
| **Phase 4** | Database Design & Migrations | ✅ Completed | 14 SQLAlchemy tables with primary/foreign keys, indexes, provenance hashes. |
| **Phase 5** | Symptom NLP Extraction | ✅ Completed | Regex + dictionary symptom extraction, clause-aware negation & severity. |
| **Phase 6** | Retrieval System (BM25 + FAISS) | ✅ Completed | BM25Okapi + FAISS IndexFlatIP (384-dim `all-MiniLM-L6-v2`) + Reciprocal Rank Fusion. |
| **Phase 7** | Evidence-Grounded RAG Generation | ✅ Completed | Strict source-grounding prompt template, Groq LLM integration with local fallback. |
| **Phase 8** | Deterministic Safety Engine | ✅ Completed | 15 clinical red-flag emergency detectors + CCRAS contraindication database. |
| **Phase 9** | Quantity & Evidence Validation | ✅ Completed | Verification of source references, units normalized, strict no-averaging conflict rule. |
| **Phase 10** | FastAPI REST Endpoints | ✅ Completed | 10 fully tested endpoints (`/health`, `/symptoms/*`, `/search/*`, `/records/*`, `/admin/*`). |
| **Phase 11** | Evaluation Framework & Benchmark | ✅ Completed | Precision@K, Recall@K, MRR, Source Attribution (100%), Quantity Fidelity (100%). |
| **Phase 12** | Comprehensive Test Suite | ✅ Completed | 26 unit and integration tests passing in pytest (NLP, BM25, FAISS, Safety, API). |
| **Phase 13** | Performance & Reliability | ✅ Completed | Persistent disk indexes, mean pooling, batch encoding, rate limiting, async dispatch. |
| **Phase 14** | Deployment & Documentation | ✅ Completed | Dockerfile, docker-compose.yml, start_backend.py, OpenAPI spec, docs. |
| **Phase 15** | Final Integration & Verification | ✅ Completed | End-to-end frontend/backend integration tested via TestClient and browser. |

---

## 2. Quantitative Evaluation Benchmark Results (K=5)

Generated via `python backend/scripts/run_evaluation.py` against 10 multi-symptom gold-standard diagnostic queries:

| Method | Precision@5 | Recall@5 | MRR | Source Attribution Accuracy | Quantity Fidelity | Unsupported Claim Rate |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **Keyword (BM25)** | 0.400 | 0.558 | 0.783 | 1.000 (100%) | 1.000 (100%) | 0.000 (0%) |
| **Semantic (FAISS)** | 0.400 | 0.550 | 0.737 | 1.000 (100%) | 1.000 (100%) | 0.000 (0%) |
| **Hybrid (RRF Fusion)** | **0.480** | **0.667** | **0.800** | **1.000 (100%)** | **1.000 (100%)** | **0.000 (0%)** |

> **Finding:** Hybrid Reciprocal Rank Fusion ($RRF(d) = \sum \frac{1}{60 + r_i(d)}$) outperforms standalone BM25 and standalone FAISS by **+20% Precision** and **+19.5% Recall**, while maintaining 100% source attribution accuracy and zero unsupported claims.

---

## 3. Architecture Overview

```
                      USER SYMPTOM QUERY
                              │
                              ▼
                       FastAPI Backend
                    (Port 8000 /api/v1)
                              │
                              ▼
                    Symptom NLP Extraction
                (Lexicon + Negation Detection)
                              │
                              ▼
                     Safety Pre-Check
                (15 Clinical Red-Flag Rules)
               ┌──────────────┴──────────────┐
       [Red Flag Found]              [No Red Flag]
               │                             │
               ▼                             ▼
      Emergency Alert               Hybrid Retrieval
     (0 remedies returned)       ┌───────────┴───────────┐
                                 ▼                       ▼
                            BM25 Okapi             FAISS Dense
                         (Inverted Index)      (all-MiniLM-L6-v2)
                                 │                       │
                                 └───────────┬───────────┘
                                             ▼
                                Reciprocal Rank Fusion
                                      (RRF k=60)
                                             │
                                             ▼
                                  Quantity Validation
                              (Strict Source Grounding)
                                             │
                                             ▼
                                       Grounded RAG
                               (Groq / Template Synthesis)
                                             │
                                             ▼
                                    Source-Backed Response
```

---

## 4. Key Files Created

### Core Application
- `backend/app/main.py` — FastAPI application with lifespan management, CORS, request IDs, rate-limiting.
- `backend/app/config.py` — Pydantic Settings loaded from `.env`.
- `backend/app/database.py` — SQLAlchemy engine, session maker, table initializer.
- `backend/app/dependencies.py` — Dependency providers for FastAPI injection.

### Database Models (`backend/app/models/`)
- `plant.py` — `MedicinalPlant`, `PlantAlias`
- `symptom.py` — `Symptom`, `Indication`
- `formulation.py` — `Formulation`, `FormulationIngredient`, `PreparationStep`
- `safety.py` — `SafetyWarning`, `Contraindication`
- `source.py` — `SourceDocument`, `SourceRecord`
- `evidence.py` — `EvidenceClassification`
- `ingestion.py` — `IngestionJob`, `EvaluationRecord`

### Services (`backend/app/services/`)
- `nlp_service.py` — Pure Python regex symptom extraction with negation scope detection.
- `embedding_service.py` — HuggingFace Transformers (`all-MiniLM-L6-v2`, 384-dim) with fallback.
- `faiss_service.py` — FAISS Inner Product index with disk persistence.
- `bm25_service.py` — Okapi BM25 keyword search with corpus persistence.
- `retrieval_service.py` — Hybrid RRF search, record pagination, quantity validation.
- `rag_service.py` — Evidence-grounded generation, source reference linking.
- `safety_service.py` — Rule-based clinical triage, emergency screening.
- `quantity_service.py` — Strict quantity validation, conflict detection without averaging.
- `llm_service.py` — Groq API integration (Llama 3.1 8B Instant) with grounded local synthesis.
- `evaluation_service.py` — Database evaluation metrics provider.
- `ingestion_service.py` — Administrative asynchronous ingestion controller.

### Data & Safety Rules
- `backend/data/raw/ayurveda_seed_data.json` — 60 curated classical monographs.
- `backend/data/raw/ACQUISITION_REPORT.md` — Provenance audit of official knowledge portals.
- `backend/safety_rules/rules.yaml` — Auditable clinical red flags and contraindications.
- `backend/data/indexes/ayurveda.index` — Binary FAISS vector index.
- `backend/data/indexes/ayurveda.meta.json` — FAISS metadata mapping.
- `backend/data/indexes/bm25_corpus.json` — Pre-tokenized BM25 inverted index.

### Operational Scripts
- `start_backend.py` — Single-command server starter on port 8000.
- `backend/scripts/run_ingestion.py` — Idempotent data ingestion runner.
- `backend/scripts/build_index.py` — Rebuilds FAISS and BM25 persistent indexes.
- `backend/scripts/run_evaluation.py` — Runs quantitative benchmarks and updates DB records.
- `backend/scripts/download_datasets.py` — Probes external AYUSH portals.

---

## 5. Verification Commands

```bash
# 1. Start the backend server
python start_backend.py

# 2. Run the complete test suite (26 tests)
python -m pytest backend/tests/ -v

# 3. Run the evaluation benchmark
python backend/scripts/run_evaluation.py

# 4. Re-run ingestion
python backend/scripts/run_ingestion.py --source all

# 5. Rebuild persistent indexes
python backend/scripts/build_index.py
```
