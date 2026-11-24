/* ============================================================
   SERVICE — Data service layer
   Switches between mock data and future API endpoints.
   Centralizes all API requests, validation, error handling.
   ============================================================ */

const AyurService = {
  /**
   * Submit symptoms and retrieve knowledge records
   * @param {SymptomSubmission} submission
   * @returns {Promise<RetrievalResponse>}
   */
  async submitSymptoms(submission) {
    if (AppConfig.DATA_MODE === 'mock') {
      return this._mockSubmit(submission);
    }
    const apiResult = await this._apiSubmit(submission);
    // If backend server is not reachable, fall back gracefully to local demo data
    if (apiResult.status === 'error' && apiResult.errorMessage && apiResult.errorMessage.includes('Could not connect')) {
      console.warn('Backend server not reachable at http://localhost:8000, using local demo data.');
      return this._mockSubmit(submission);
    }
    return apiResult;
  },

  /**
   * Get research evaluation metrics
   * @returns {Promise<ResearchMetrics>}
   */
  async getMetrics() {
    if (AppConfig.DATA_MODE === 'mock') {
      return this._mockMetrics();
    }
    return this._apiGetMetrics();
  },

  /**
   * Get symptom chip suggestions
   * @returns {Promise<string[]>}
   */
  async getSymptomSuggestions() {
    if (AppConfig.DATA_MODE === 'mock') {
      return Promise.resolve(MOCK_SYMPTOM_CHIPS);
    }
    // Future: fetch from API
    return Promise.resolve([]);
  },

  // ── Mock Implementations ──

  async _mockSubmit(submission) {
    // Simulate network delay
    await new Promise(resolve => setTimeout(resolve, 1200));

    if (!submission.rawText || submission.rawText.trim().length < 3) {
      return {
        ...DataModel.createEmptyResponse(),
        status: 'error',
        errorMessage: 'Please describe your symptoms in more detail.',
        isDemoData: true,
      };
    }

    const response = selectMockResponse(submission.rawText);
    response.originalText = submission.rawText;
    response.timestamp = new Date().toISOString();
    return response;
  },

  async _mockMetrics() {
    return {
      precisionAtK: null,
      recallAtK: null,
      mrr: null,
      sourceAttributionAccuracy: null,
      quantityFidelity: null,
      unsupportedClaimRate: null,
      evaluationDate: null,
      hasData: false,
    };
  },

  // ── API Implementations (future) ──

  async _apiSubmit(submission) {
    const url = resolveEndpoint('submitSymptoms');
    if (!url) throw new Error('API endpoint not configured');

    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), AppConfig.API_TIMEOUT_MS);

      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(submission),
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        return {
          ...DataModel.createEmptyResponse(),
          status: 'error',
          errorMessage: errorData.detail || `Server error (${response.status})`,
          isDemoData: false,
        };
      }

      const data = await response.json();
      data.isDemoData = false;
      return this._normalizeResponse(data);
    } catch (error) {
      if (error.name === 'AbortError') {
        return {
          ...DataModel.createEmptyResponse(),
          status: 'error',
          errorMessage: 'Request timed out. The service may be experiencing high load.',
          isDemoData: false,
        };
      }
      return {
        ...DataModel.createEmptyResponse(),
        status: 'error',
        errorMessage: 'Could not connect to the retrieval service. Please check your connection.',
        isDemoData: false,
      };
    }
  },

  async _apiGetMetrics() {
    const url = resolveEndpoint('getMetrics');
    if (!url) return this._mockMetrics();

    try {
      const response = await fetch(url);
      if (!response.ok) throw new Error('Failed to fetch metrics');
      const data = await response.json();
      data.hasData = true;
      return data;
    } catch {
      return this._mockMetrics();
    }
  },

  /**
   * Normalize API response to ensure all expected fields exist
   */
  _normalizeResponse(data) {
    return {
      requestId: data.requestId || null,
      originalText: data.originalText || '',
      normalizedSymptoms: Array.isArray(data.normalizedSymptoms) ? data.normalizedSymptoms : [],
      records: Array.isArray(data.records) ? data.records.filter(DataModel.isValidRecord) : [],
      retrievalMethod: data.retrievalMethod || null,
      totalResults: data.totalResults || 0,
      status: data.status || 'success',
      errorMessage: data.errorMessage || null,
      timestamp: data.timestamp || null,
      isDemoData: data.isDemoData || false,
      safetyAlert: data.safetyAlert || null,
      syndromeAlert: data.syndromeAlert || null,
      differentialDiagnoses: Array.isArray(data.differentialDiagnoses) ? data.differentialDiagnoses : [],
      primaryDiagnosis: data.primaryDiagnosis || null,
      followUpQuestions: Array.isArray(data.followUpQuestions) ? data.followUpQuestions : [],
      clinicalSummary: data.clinicalSummary || null,
    };
  },
};
