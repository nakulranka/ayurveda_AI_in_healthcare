# AyurVidya — Evidence-Grounded Ayurvedic Knowledge & Differential Diagnosis Explorer

A research prototype for exploring documented traditional Ayurvedic home-remedy information using weighted probabilistic differential diagnosis across 100 prevalent diseases in India, dense semantic retrieval, and Retrieval-Augmented Generation (RAG).

## Overview

AyurVidya provides an intuitive interface for users to describe symptoms in natural language, analyzes multi-symptom clinical presentations against a curated 100-disease diagnostic engine, and retrieves source-attributed Ayurvedic remedies. Each result includes clinical differential diagnoses, distinguishing markers, recommended laboratory tests, doctor follow-up questions, source attributions, preparation methods, and safety warnings drawn from CCRAS and pharmacopoeial databases.

> **Important:** This is an academic research prototype. It does not replace professional medical diagnosis, emergency triage, or clinical care from a qualified healthcare provider.

---

## Complete Startup Guide (From Repository Clone)

Follow these step-by-step instructions to get the complete AyurVidya application (both backend and frontend) running locally on your machine.

### Prerequisites

Ensure you have the following installed on your system:
- **Git** ([Download Git](https://git-scm.com/))
- **Python 3.10+** (Tested through Python 3.14 — [Download Python](https://www.python.org/downloads/))
- **Modern Web Browser** (Google Chrome, Mozilla Firefox, Microsoft Edge, or Safari)
- *(Optional)* Free **Groq API Key** for neural LLM generation ([Groq Console](https://console.groq.com/)). If unset, the backend automatically uses grounded clinical template synthesis fallback.

---

### Step 1: Clone the Repository

Open your terminal (PowerShell, Command Prompt, or Bash) and clone the repository:

```bash
git clone https://github.com/your-username/AI_in_healthcare.git
cd AI_in_healthcare
```

---

### Step 2: Create & Activate a Python Virtual Environment

Isolating dependencies within a virtual environment is strongly recommended:

#### Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
*(If PowerShell restricts script execution, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`)*

#### Windows (Command Prompt):
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

#### macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

---

### Step 3: Install Dependencies

Install all required Python packages for FastAPI, PyTorch, Transformers, FAISS, BM25, and Pytest:

```bash
pip install -r requirements.txt
```

*(Alternatively: `pip install -r backend/requirements.txt`)*

---

### Step 4: Environment Configuration (Optional)

AyurVidya comes pre-configured with SQLite (`ayurvidya.db`), pre-indexed FAISS/BM25 vectors, and the 100-disease clinical dataset.

To configure optional environment variables such as a Groq API key:

#### Windows (PowerShell):
```powershell
Copy-Item backend\.env.example backend\.env
```

#### macOS / Linux:
```bash
cp backend/.env.example backend/.env
```

Open `backend/.env` in any text editor and optionally set your API key:
```env
GROQ_API_KEY=your_groq_api_key_here
```

---

### Step 5: Start the FastAPI Backend Server

Run the backend server from the project root directory. You can start it in either of two ways:

#### Option A: Using the convenience launcher:
```bash
python start_backend.py
```

#### Option B: Using Uvicorn directly:
```bash
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

When successfully started, the console will display:
```
============================================================
🌿 Starting AyurVidya FastAPI Backend...
API Documentation: http://localhost:8000/docs
Health Status:     http://localhost:8000/health
============================================================

INFO:     Started server process
INFO:AyurVidya:Initializing AyurVidya database schema...
INFO:AyurVidya:Warming retrieval indexes...
INFO:AyurVidya:AyurVidya Backend is ready to accept requests.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

#### Verify Backend Status:
- **API Health Check:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- **Interactive Swagger Documentation:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **OpenAPI JSON Spec:** [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)

---

### Step 6: Start the Frontend Application

Open a **second terminal window**, navigate to the project directory, and start the static web server:

```bash
cd AI_in_healthcare
python -m http.server 8080
```

Open your web browser and navigate to:
```
http://localhost:8080
```

The frontend SPA connects directly to your live FastAPI backend on `http://localhost:8000/api/v1`. If the backend is ever offline, the frontend seamlessly switches to local demo mode.

---

### Step 7: Running the Test Suites

AyurVidya includes a comprehensive automated test suite (259 passing tests) verifying clinical differential diagnosis accuracy, symptom extraction, FAISS semantic search, BM25 retrieval, and API endpoints:

#### Run Full Backend Test Suite (259 tests):
```bash
python -m pytest backend/tests/ -v
```

#### Run 100-Disease Differential Diagnosis Validation Suite (228 tests):
```bash
python -m pytest backend/tests/test_differential_diagnosis.py -v
```

#### Run Retrieval Benchmark (Precision@K, Recall@K, MRR):
```bash
python backend/scripts/run_evaluation.py
```

---

## Common Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `[WinError 10048] only one usage of each socket address is normally permitted` | Another process is already running on port 8000 or 8080. | Stop the existing server, or terminate lingering Python processes via Task Manager / PowerShell: `Get-Process python \| Stop-Process`. |
| `Request timed out. The service may be experiencing high load.` | Embedding model cold-start on first query. | The embedding model (`sentence-transformers/all-MiniLM-L6-v2`) is pre-warmed on backend startup, and client timeout is set to 45s. Subsequent queries execute in < 15ms. |
| `ModuleNotFoundError: No module named 'fastapi'` | Virtual environment is not activated or packages were installed in a different Python environment. | Activate your virtual environment (`.\venv\Scripts\Activate.ps1`) and run `pip install -r requirements.txt`. |
| Frontend displays "Demo Mode" banner | Backend is not running or `DATA_MODE` is set to `mock`. | Ensure backend is running on `http://localhost:8000`, and confirm `DATA_MODE: 'api'` in `js/config.js`. |

---

## Clinical Architecture

### 1. 100 Prevalent Diseases Dataset (`DIS-001` to `DIS-100`)
Located in `backend/data/diseases/diseases_100.json`. Contains exactly 100 structured diseases covering:
- **Infectious & Vector-borne:** Dengue, Malaria, Chikungunya, Typhoid, Tuberculosis, Scrub Typhus, Leptospirosis, Kala-azar, Rabies.
- **Waterborne & Foodborne:** Cholera, Gastroenteritis, Food Poisoning, Amoebic Dysentery, Bacillary Dysentery, Giardiasis, Enteric Fever.
- **Respiratory:** Influenza, COVID-19, Pneumonia, Bronchitis, Asthma, COPD, Pharyngitis, Sinusitis, Allergic Rhinitis.
- **Hepatic & Biliary:** Viral Hepatitis A/B/C/E, Clinical Jaundice, Alcoholic Liver Disease, NAFLD, Cirrhosis, Cholecystitis, Gallstones.
- **Gastrointestinal:** GERD, Peptic Ulcer Disease, Gastritis, IBS, Appendicitis, Ulcerative Colitis, Crohn's, Piles, Anal Fissure.
- **Renal & Urological:** UTI, Kidney Stones, Pyelonephritis, Chronic Kidney Disease, BPH, Nephrotic Syndrome.
- **Cardiovascular:** Essential Hypertension, Coronary Artery Disease, Myocardial Infarction, Heart Failure, Peripheral Artery Disease.
- **Endocrine & Metabolic:** Type 2 Diabetes, Type 1 Diabetes, Hypothyroidism, Hyperthyroidism, Iron Deficiency Anemia, Vitamin D Deficiency, Vitamin B12 Deficiency, Gout, Dyslipidemia, Obesity/Metabolic Syndrome.
- **Neurological & Psychiatric:** Migraine, Tension Headache, Cluster Headache, Vertigo/BPPV, Bell's Palsy, Sciatica, GAD, Major Depression, Insomnia.
- **Musculoskeletal:** Osteoarthritis, Rheumatoid Arthritis, Cervical Spondylosis, Lumbar Spondylosis, Fibromyalgia, Frozen Shoulder, Osteoporosis.
- **Dermatological:** Atopic Eczema, Psoriasis, Scabies, Tinea (Ringworm), Urticaria, Acne Vulgaris, Vitiligo.

Every disease contains 26 standardized clinical and Ayurvedic fields: IDs, synonyms, description, characteristic symptoms, common symptoms, distinguishing features, causes, risk factors, typical combinations, differential diagnoses, recommended diagnostic tests, emergency warning signs, Ayurvedic classification, primary plant, botanical name, part used, preparation method, documented dosage, contraindications, drug interactions, evidence quality, and primary source references.

### 2. Symptom Normalization Engine (`symptom_normalizer.py`)
- Standardizes 350+ clinical and Ayurvedic symptom concepts.
- Recognizes Indian colloquial terms and transliterated Hindi (e.g., *"piliya"*, *"peeli aankhen"*, *"dast"*, *"loose motions"*, *"pet me jalan"*, *"khatti dakar"*, *"sir dard"*, *"ghutno me dard"*, *"badan dard"*, *"dum phoolna"*).
- Detects negation boundaries (*"no fever"*, *"without cough"*, *"denies vomiting"*).
- Corrects common typos (*"diziness"*, *"vomting"*, *"headach"*, *"diarhea"*).

### 3. Weighted Differential Diagnosis Engine (`differential_engine.py`)
Scores user symptoms against all 100 diseases simultaneously:
$$\text{Score} = 3.5 \times N_{\text{characteristic}} + 2.0 \times N_{\text{common}} + 0.8 \times N_{\text{less\_common}} + \text{Synergy Bonus} - \text{Negation Penalty} + \text{Keyword Overlap}$$
- Produces calibrated match percentage (0–98%) and confidence tiers (*High Match*, *Moderate Match*, *Possible Consideration*).
- Outputs Top 1–5 candidate ranking, matched vs. unmatched symptoms, distinguishing markers, laboratory confirmation tests, and follow-up questions for the patient's physician.

### 4. Dense Vector Retrieval + BM25 Hybrid Search
- Preserves the existing `sentence-transformers/all-MiniLM-L6-v2` dense embedding model (384-dimensional IndexFlatIP FAISS index).
- Combines lexical Okapi BM25 and dense vector cosine similarity with reciprocal rank fusion (RRF).
- Delivers disease-specific herbal formulations directly linked to the identified clinical condition.

---

## Project Structure

```
AI_in_healthcare/
├── index.html                           # Main SPA HTML entry point
├── README.md                            # Comprehensive startup & architecture guide
├── requirements.txt                     # Root Python dependencies
├── start_backend.py                     # Convenience launcher for FastAPI backend
├── ayurvidya.db                         # SQLite relational database
├── backend/
│   ├── requirements.txt                 # Backend dependencies
│   ├── .env.example                     # Environment template
│   ├── app/
│   │   ├── main.py                      # FastAPI lifespan, routes, CORS
│   │   ├── database.py                  # SQLAlchemy engine & session
│   │   ├── dependencies.py              # Dependency injection
│   │   ├── models/                      # Database entities (Monographs, Formulations)
│   │   ├── schemas/retrieval.py         # Pydantic 2.x API contracts
│   │   ├── services/
│   │   │   ├── differential_engine.py   # 100-disease differential diagnostic inference
│   │   │   ├── symptom_normalizer.py    # 350+ symptom normalization & negation engine
│   │   │   ├── disease_remedy_service.py# Condition-specific herbal remedy mapping
│   │   │   ├── embedding_service.py     # HuggingFace MiniLM-L6-v2 vector embeddings
│   │   │   ├── faiss_service.py         # 384-dim dense vector search
│   │   │   ├── bm25_service.py          # Okapi BM25 lexical search
│   │   │   ├── hybrid_retriever.py      # Reciprocal rank fusion retriever
│   │   │   └── llm_service.py           # Grounded RAG synthesis
│   │   └── routers/symptoms.py          # API endpoints (/submit, /extract, /suggestions)
│   ├── data/
│   │   ├── diseases/
│   │   │   ├── diseases_100.json        # Compiled 100-disease dataset (522 KB)
│   │   │   ├── disease_definitions.py   # Aggregator and validator
│   │   │   ├── group_1.py               # Infectious, Vector-borne, Respiratory (DIS-001 - 034)
│   │   │   ├── group_2.py               # Hepatic, GI, Renal, Cardiovascular (DIS-035 - 067)
│   │   │   └── group_3.py               # Endocrine, Neuro, Musculoskeletal, Skin (DIS-068 - 100)
│   │   └── indexes/                     # Persistent FAISS and BM25 index artifacts
│   └── tests/
│       ├── test_differential_diagnosis.py # 228 automated differential diagnosis tests
│       ├── test_api.py                  # API endpoint integration tests
│       ├── test_faiss.py                # Dense vector retrieval tests
│       ├── test_bm25.py                 # BM25 lexical search tests
│       └── test_nlp.py                  # Tokenization & extraction tests
├── css/
│   ├── tokens.css                       # Design tokens (Cerulean #2a90b8, Powder #badeed, Coral #f56477)
│   ├── base.css                         # Global reset & typography
│   ├── components.css                   # Differential cards, syndrome banners, chips
│   ├── layout.css                       # Header, footer, responsive grid
│   └── pages.css                        # Search, results, and detail views
├── js/
│   ├── config.js                        # App configuration (DATA_MODE, API_BASE_URL, timeout)
│   ├── icons.js                         # Inline SVG icon library
│   ├── data-model.js                    # Client data contracts & validation
│   ├── service.js                       # HTTP client & response normalizer
│   ├── components.js                    # UI components (Differential cards, remedy cards)
│   ├── pages.js                         # SPA page controllers & state management
│   ├── router.js                        # Client-side hash routing
│   └── app.js                           # App initialization
└── tests/
    └── test.html                        # Browser-based frontend test runner
```

---

## Design System — Cosmic Ayurveda

### Aesthetic Philosophy
The interface embodies a "Cosmic Ayurveda" aesthetic inspired by classical Vedic macrocosm-microcosm philosophy (*Yathā piṇḍe tathā brahmāṇḍe* — "As is the cosmic body, so is the personal body"). Deep astral slate surfaces, solid planes, and crisp architectural lines honor classical scholarly heritage.

### Color Palette & Constraints
- **Celestial Cerulean** (`#2a90b8`): Primary actions, active chips, and brand identity.
- **Ethereal Powder Blue** (`#badeed`): Headings, subtitles, and subtle borders.
- **Sacred Coral-Rose** (`#f56477`): Emergency notices and clinical triage warnings.
- **Zero Gradients & Zero Neons:** Clean, accessible solid surfaces with high contrast (WCAG AA/AAA).

---

## Knowledge Sources & Pharmacopoeias

- [IMPPAT 2.0](https://cb.imsc.res.in/imppat/) — Indian Medicinal Plants, Phytochemistry and Therapeutics
- [CCRAS](https://ccras.nic.in/) — Central Council for Research in Ayurvedic Sciences, Ministry of AYUSH
- [AYUSH Research Portal](https://ayushportal.nic.in/) — Ministry of AYUSH, Government of India
- **The Ayurvedic Pharmacopoeia of India (API)**, Parts I & II (Formulations), Ministry of AYUSH
- Classical Compendia: *Charaka Samhita*, *Sushruta Samhita*, *Ashtanga Hridaya*, *Bhavaprakasha Nighantu*, *Bhaishajya Ratnavali*, and *Sharangadhara Samhita*.

---

## License

For academic and research purposes only.
