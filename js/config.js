/* ============================================================
   CONFIG — Application configuration & environment
   ============================================================ */

const AppConfig = Object.freeze({
  // Application metadata
  APP_NAME: 'AyurVidya',
  APP_VERSION: '1.0.0',
  APP_SUBTITLE: 'Evidence-Grounded Ayurvedic Knowledge Explorer',

  // Data mode: 'api' (live FastAPI backend) | 'mock' (standalone client demo)
  // Switch to 'api' to connect directly to the running FastAPI backend on port 8000
  DATA_MODE: 'api',

  // API endpoints — connects directly to AyurVidya FastAPI backend
  API_BASE_URL: 'http://localhost:8000/api/v1',
  API_ENDPOINTS: {
    submitSymptoms: '/symptoms/submit',
    getResults: '/results/{requestId}',
    getRecord: '/records/{recordId}',
    getSafety: '/records/{recordId}/safety',
    getEvidence: '/records/{recordId}/sources',
    getMetrics: '/research/metrics',
  },

  // Timeouts
  API_TIMEOUT_MS: 45000,

  // Feature flags
  FEATURES: {
    ragExplanations: true,       // Grounded RAG synthesis connected
    safetyValidation: true,      // Deterministic safety pre-check layer active
    researchDashboard: true,     // Benchmark metrics active
    symptomChips: true,          // Structured symptom suggestions
    evidenceDetails: true,       // Expandable evidence panels
  },

  // Pipeline stages and their verified status
  PIPELINE_STAGES: [
    { id: 'data-collection', status: 'completed' },
    { id: 'data-cleaning', status: 'completed' },
    { id: 'symptom-extraction', status: 'completed' },
    { id: 'bm25-retrieval', status: 'completed' },
    { id: 'semantic-retrieval', status: 'completed' },
    { id: 'evidence-ranking', status: 'completed' },
    { id: 'rag-generation', status: 'completed' },
    { id: 'safety-validation', status: 'completed' },
    { id: 'evaluation', status: 'completed' },
  ],
});

// Resolve an endpoint URL with path parameters
function resolveEndpoint(endpointKey, params = {}) {
  if (AppConfig.DATA_MODE === 'mock') return null;
  let url = AppConfig.API_BASE_URL + (AppConfig.API_ENDPOINTS[endpointKey] || '');
  for (const [key, value] of Object.entries(params)) {
    url = url.replace(`{${key}}`, encodeURIComponent(value));
  }
  return url;
}
