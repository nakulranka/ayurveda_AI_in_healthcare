/* ============================================================
   SERVICE — Data service layer
   Connects to live FastAPI backend with graceful demo fallback.
   Centralizes all API requests, validation, and error handling.
   ============================================================ */

const AyurService = {
  /**
   * Submit symptoms and retrieve differential diagnosis + knowledge records
   */
  async submitSymptoms(submission) {
    if (AppConfig.DATA_MODE === 'mock') {
      return this._mockSubmit(submission);
    }
    const apiResult = await this._apiSubmit(submission);
    if (apiResult.status === 'error' && apiResult.errorMessage && apiResult.errorMessage.includes('Could not connect')) {
      console.warn('Backend server not reachable, falling back to local demo data.');
      return this._mockSubmit(submission);
    }
    return apiResult;
  },

  /**
   * Extract normalized symptoms from free text via /api/v1/symptoms/extract
   */
  async extractSymptoms(rawText) {
    if (AppConfig.DATA_MODE === 'mock' || !rawText || rawText.trim().length < 3) {
      return [];
    }
    const url = resolveEndpoint('extractSymptoms');
    if (!url) return [];
    try {
      const res = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ rawText: rawText.trim(), selectedChips: [] }),
      });
      if (!res.ok) return [];
      const data = await res.json();
      return Array.isArray(data) ? data : [];
    } catch {
      return [];
    }
  },

  /**
   * Get symptom chip suggestions from backend with mock fallback
   */
  async getSymptomSuggestions() {
    if (AppConfig.DATA_MODE === 'mock') {
      return Promise.resolve(MOCK_SYMPTOM_CHIPS);
    }
    const url = resolveEndpoint('getSuggestions');
    if (!url) return MOCK_SYMPTOM_CHIPS;
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 5000);
      const response = await fetch(url, { signal: controller.signal });
      clearTimeout(timeoutId);
      if (!response.ok) return MOCK_SYMPTOM_CHIPS;
      const data = await response.json();
      return Array.isArray(data) && data.length > 0 ? data : MOCK_SYMPTOM_CHIPS;
    } catch {
      return MOCK_SYMPTOM_CHIPS;
    }
  },

  /**
   * List paginated monographs from /api/v1/records
   */
  async listRecords({ page = 1, pageSize = 12, sortBy = null } = {}) {
    if (AppConfig.DATA_MODE === 'mock') {
      return this._mockListRecords(page, pageSize);
    }
    const base = resolveEndpoint('listRecords');
    if (!base) return this._mockListRecords(page, pageSize);
    const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) });
    if (sortBy) params.set('sort_by', sortBy);
    try {
      const response = await fetch(`${base}?${params.toString()}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      return {
        records: Array.isArray(data.records) ? data.records : [],
        total: data.total || 0,
        page: data.page || page,
        pageSize: data.pageSize || pageSize,
        totalPages: data.totalPages || 1,
        isDemoData: false,
      };
    } catch {
      return this._mockListRecords(page, pageSize);
    }
  },

  /**
   * Fetch single monograph details by ID from /api/v1/records/{recordId}
   */
  async getRecordById(recordId) {
    if (AppConfig.DATA_MODE === 'mock') {
      return this._mockGetRecordById(recordId);
    }
    const url = resolveEndpoint('getRecord', { recordId });
    if (!url) return this._mockGetRecordById(recordId);
    try {
      const response = await fetch(url);
      if (!response.ok) return this._mockGetRecordById(recordId);
      return await response.json();
    } catch {
      return this._mockGetRecordById(recordId);
    }
  },

  /**
   * Run keyword, semantic, or hybrid search via /api/v1/search/{method}
   */
  async searchCatalog(query, method = 'hybrid', k = 12) {
    const endpointMap = {
      keyword: 'searchKeyword',
      semantic: 'searchSemantic',
      hybrid: 'searchHybrid',
    };
    const key = endpointMap[method] || 'searchHybrid';
    const url = resolveEndpoint(key);
    if (!url) {
      return this._mockSearchCatalog(query, method);
    }
    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: query.trim(), k, method }),
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      return {
        query: data.query || query,
        method: data.method || method,
        totalResults: data.totalResults || 0,
        records: Array.isArray(data.records) ? data.records : [],
        isDemoData: false,
      };
    } catch {
      return this._mockSearchCatalog(query, method);
    }
  },

  /**
   * Get research evaluation metrics
   */
  async getMetrics() {
    if (AppConfig.DATA_MODE === 'mock') {
      return this._mockMetrics();
    }
    return this._apiGetMetrics();
  },

  /**
   * Get retrieval pipeline metadata from /api/v1/research/pipeline-info
   */
  async getPipelineInfo() {
    const url = resolveEndpoint('getPipelineInfo');
    if (!url) return null;
    try {
      const response = await fetch(url);
      if (!response.ok) return null;
      return await response.json();
    } catch {
      return null;
    }
  },

  /**
   * Get live backend health details
   */
  async getHealthStatus() {
    if (AppConfig.DATA_MODE === 'mock' || !AppConfig.HEALTH_URL) {
      return { status: 'demo', components: {} };
    }
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 4000);
      const response = await fetch(AppConfig.HEALTH_URL, { signal: controller.signal });
      clearTimeout(timeoutId);
      if (!response.ok) return { status: 'degraded', components: {} };
      return await response.json();
    } catch {
      return { status: 'offline', components: {} };
    }
  },

  // ── Mock Implementations ──

  async _mockSubmit(submission) {
    await new Promise(resolve => setTimeout(resolve, 450));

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

  _allMockRecords() {
    const seen = new Map();
    Object.values(MOCK_RESPONSES).forEach(resp => {
      (resp.records || []).forEach(rec => {
        if (!seen.has(rec.id)) seen.set(rec.id, rec);
      });
    });
    return Array.from(seen.values());
  },

  _mockListRecords(page = 1, pageSize = 12) {
    const all = this._allMockRecords();
    const start = (page - 1) * pageSize;
    return {
      records: all.slice(start, start + pageSize),
      total: all.length,
      page,
      pageSize,
      totalPages: Math.max(1, Math.ceil(all.length / pageSize)),
      isDemoData: true,
    };
  },

  _mockGetRecordById(recordId) {
    return this._allMockRecords().find(r => r.id === recordId) || null;
  },

  _mockSearchCatalog(query, method) {
    const q = (query || '').toLowerCase();
    const all = this._allMockRecords();
    const matched = all.filter(r =>
      (r.commonName && r.commonName.toLowerCase().includes(q)) ||
      (r.botanicalName && r.botanicalName.toLowerCase().includes(q)) ||
      (r.traditionalUse && r.traditionalUse.toLowerCase().includes(q))
    );
    const results = matched.length > 0 ? matched : (selectMockResponse(query).records || []);
    return {
      query,
      method,
      totalResults: results.length,
      records: results,
      isDemoData: true,
    };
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

  // ── API Implementations ──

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
      data.hasData = data.hasData !== undefined ? data.hasData : true;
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
