# AyurVidya — Evidence-Grounded Ayurvedic Knowledge Explorer

A research prototype for exploring documented traditional Ayurvedic home-remedy information using semantic retrieval and Retrieval-Augmented Generation (RAG).

## Overview

AyurVidya provides an intuitive interface for users to describe symptoms in natural language and retrieve documented Ayurvedic knowledge records. Each result includes source attributions, preparation details, and safety information drawn from curated databases.

**Important:** This is a research prototype. It does not diagnose conditions or replace advice from a qualified healthcare professional.

## Quick Start

### Running the FastAPI Backend

The backend is built with FastAPI, SQLite/PostgreSQL, FAISS, Sentence Transformers, and Okapi BM25.

```bash
# 1. Start the backend server (runs on http://localhost:8000)
python start_backend.py

# 2. View interactive OpenAPI documentation
# Open http://localhost:8000/docs in your browser

# 3. Run the backend unit & integration test suite (26 tests)
python -m pytest backend/tests/ -v

# 4. Run the quantitative retrieval evaluation benchmark (Precision@K, Recall@K, MRR)
python backend/scripts/run_evaluation.py
```

### Running the Frontend

The frontend Single Page Application (SPA) connects to the live FastAPI backend by default (`DATA_MODE: 'api'`). If the backend is not started, it falls back seamlessly to demo mode for offline exploration.

1. Start the static file server:
```bash
python -m http.server 8080
```
2. Open `http://localhost:8080` in your web browser.

### Environment Configuration

Configuration is located in `backend/.env` (backend) and `js/config.js` (frontend):

```bash
# Optional: Set your Groq API key for neural LLM generation
GROQ_API_KEY=your_key_here
```

```javascript
const AppConfig = {
  // 'api' connects to FastAPI backend; 'mock' uses local demo data
  DATA_MODE: 'api',
  API_BASE_URL: 'http://localhost:8000/api/v1',
};
```

## Project Structure

```
AI_in_healthcare/
├── index.html              # Main HTML entry point
├── README.md               # This file
├── css/
│   ├── tokens.css          # Design tokens (colors, typography, spacing)
│   ├── base.css            # Reset, global styles, typography
│   ├── components.css      # Reusable UI components
│   ├── layout.css          # Header, footer, grids, responsive
│   └── pages.css           # Page-specific styles
├── js/
│   ├── config.js           # Application configuration
│   ├── icons.js            # SVG icon library (Lucide-style)
│   ├── data-model.js       # Data contracts and validation
│   ├── mock-data.js        # Demo data (clearly labeled)
│   ├── service.js          # Service layer (mock ↔ API)
│   ├── components.js       # Reusable rendering components
│   ├── pages.js            # Page rendering and interactions
│   ├── router.js           # Hash-based SPA router
│   └── app.js              # Application initialization
└── tests/
    └── test.html           # Frontend tests
```

## Architecture

### Service Layer

The `AyurService` in `js/service.js` provides a unified interface that switches between mock data and API calls:

```javascript
// Submit symptoms
const response = await AyurService.submitSymptoms({ rawText: "dry cough" });

// Get metrics
const metrics = await AyurService.getMetrics();
```

### Data Contracts

See `js/data-model.js` for the complete data model. Key types:

- **RetrievalResponse** — Full response with records, symptoms, and metadata
- **KnowledgeRecord** — Individual remedy record with sources and safety
- **SourceReference** — Source attribution with excerpts
- **SafetyFinding** — Safety information with severity levels
- **QuantityInfo** — Quantity data with conflict detection

All fields that may be absent use `null` values, not assumed defaults.

### API Integration

When the FastAPI backend is ready:

1. Set `DATA_MODE: 'api'` in `config.js`
2. Set `API_BASE_URL` to your backend URL
3. Map response fields to the frontend data model in `service._normalizeResponse()`

#### Expected API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/symptoms/submit` | POST | Submit symptom text, receive results |
| `/results/{requestId}` | GET | Retrieve results by request ID |
| `/records/{recordId}` | GET | Get a specific knowledge record |
| `/safety/{recordId}` | GET | Get safety information |
| `/evidence/{recordId}` | GET | Get evidence details |
| `/research/metrics` | GET | Get evaluation metrics |

#### Request Format

```json
{
  "rawText": "I have a dry cough and throat irritation",
  "selectedChips": ["Cough", "Sore throat"]
}
```

#### Response Format

See `js/data-model.js` for the complete TypeDoc-style specification of the `RetrievalResponse` type.

### Component Architecture

Components in `js/components.js` are pure rendering functions that return HTML strings:

- `Components.symptomPanel()` — Symptom input form
- `Components.resultRecord()` — Individual result card
- `Components.sourceCitation()` — Source attribution display
- `Components.safetyItem()` — Safety warning display
- `Components.loadingState()` — Loading skeleton
- `Components.errorState()` — Error display
- `Components.emptyState()` — No-results display
- `Components.demoBanner()` — Demo data indicator
- `Components.accordion()` — Expandable content
- `Components.pipelineStep()` — Methodology pipeline step
- `Components.metricCard()` — Research metric display

## Design System — Cosmic Ayurveda

### Aesthetic Philosophy
The interface embodies a "Cosmic Ayurveda" aesthetic inspired by classical Ayurvedic macrocosm-microcosm philosophy (*Yathā piṇḍe tathā brahmāṇḍe* — "As is the cosmic body, so is the personal body"). Deep astral slate surfaces, solid planes, and crisp geometric lines honor the Vedic scholarly lineage without relying on generic AI chatbot tropes or synthetic decorations.

### Strict Negative Constraints & Palette
- **Palette Anchors:**
  - `var(--color-primary-600)` (`#2a90b8`): Celestial Cerulean Blue (Ākāśa & Jala, Primary Actions)
  - `var(--color-powder-300)` (`#badeed`): Ethereal Powder Blue (Soma, Titles, Subtle Borders, Badges)
  - `var(--color-accent-500)` (`#f56477`): Sacred Coral-Rose (Agni, Clinical Alerts, High-Relevance Highlights)
- **Zero Gradients:** Absolutely no linear or radial gradients on buttons, cards, or backgrounds. Pure solid surfaces.
- **Zero Neons:** No fluorescent glows or oversaturated neon effects.
- **Restrained Shadows (Max 2 Types):**
  1. Accessible focus rings: `0 0 0 3px rgba(42, 144, 184, 0.5)`
  2. Floating modals and toasts: `0 16px 40px rgba(0, 0, 0, 0.7)`
  - Cards, buttons, tables, and badges strictly use solid surfaces with crisp `1px` architectural borders and zero box-shadow.
- **Iconography:** Inline Lucide-style SVG icons only; zero emojis in user-interface elements.
- **Interactivity:**
  - Real-time character counter (`0 / 500`) and instant clear button on symptom entry
  - Quick clinical symptom suggestion chips
  - Interactive filter toolbar (`All Remedies`, `High Match ≥85%`, `Documented Dosage`)
  - Interactive Emergency Red-Flag Clinical Screener with instant triaging
  - One-click citation copying with floating toast notification
  - Expandable evidence and safety accordions with smooth SVG rotation
  - Full WCAG AA/AAA color contrast and reduced-motion compliance

## Knowledge Sources

- [IMPPAT 2.0](https://cb.imsc.res.in/imppat/) — Indian Medicinal Plants, Phytochemistry and Therapeutics
- [CCRAS](https://ccras.nic.in/) — Central Council for Research in Ayurvedic Sciences
- [AYUSH Research Portal](https://ayushportal.nic.in/) — Ministry of AYUSH, Government of India

## License

For academic and research purposes.
