/* ============================================================
   DATA MODEL — Frontend-facing data contracts
   Typed documentation for future API integration
   ============================================================ */

/**
 * @typedef {Object} SymptomSubmission
 * @property {string} rawText - Original symptom description
 * @property {string[]} [selectedChips] - Optional structured symptom selections
 */

/**
 * @typedef {Object} NormalizedSymptom
 * @property {string} label - Display label
 * @property {string} [standardizedTerm] - SNOMED/MeSH normalized term
 * @property {number} [confidence] - 0-1 confidence of extraction
 */

/**
 * @typedef {Object} SourceReference
 * @property {string} sourceTitle - Title of the source document
 * @property {string} sourceOrganization - Publishing organization
 * @property {string|null} sourceUrl - URL to original record (nullable)
 * @property {string|null} recordId - Internal record identifier (nullable)
 * @property {string|null} supportingExcerpt - Relevant passage from source (nullable)
 * @property {string|null} evidenceCategory - e.g. 'Traditional text', 'Clinical study', 'Pharmacological' (nullable)
 * @property {string|null} sourceType - e.g. 'Database', 'Journal', 'Compendium' (nullable)
 */

/**
 * @typedef {Object} SafetyFinding
 * @property {'high'|'medium'|'low'|'info'} severity
 * @property {string} category - e.g. 'Contraindication', 'Interaction', 'Missing data', 'Quantity conflict'
 * @property {string} description
 * @property {string|null} sourceAttribution - Where this safety info comes from (nullable)
 */

/**
 * @typedef {Object} QuantityInfo
 * @property {string|null} value - Documented quantity (nullable if not available)
 * @property {string|null} unit - Unit of measurement (nullable)
 * @property {boolean} isFromSource - Whether this quantity is source-supported
 * @property {boolean} hasConflict - Whether multiple sources disagree
 * @property {string[]} [conflictingSources] - Sources with differing quantities
 * @property {string|null} [conflictDetails] - Description of conflicts
 */

/**
 * @typedef {Object} KnowledgeRecord
 * @property {string} id - Unique record identifier
 * @property {string} commonName - Common ingredient name
 * @property {string|null} botanicalName - Scientific name (nullable)
 * @property {string|null} sanskritName - Traditional name (nullable)
 * @property {string|null} plantPart - e.g. 'Root', 'Leaf', 'Bark' (nullable)
 * @property {string|null} traditionalUse - Documented use description (nullable)
 * @property {string|null} preparationMethod - How to prepare (nullable)
 * @property {QuantityInfo|null} quantity - Quantity information (nullable)
 * @property {SourceReference[]} sources - Source attributions
 * @property {SafetyFinding[]} safetyFindings - Safety information
 * @property {number|null} relevanceScore - Retrieval relevance (nullable, 0-1)
 * @property {string|null} ragExplanation - Generated explanation (nullable)
 * @property {boolean} ragExplanationIsGenerated - Flag for generated content
 * @property {Object|null} missingFields - Which fields are absent
 */

/**
 * @typedef {Object} RetrievalResponse
 * @property {string} requestId - Unique request identifier
 * @property {string} originalText - User's original symptom text
 * @property {NormalizedSymptom[]} normalizedSymptoms - Extracted symptoms
 * @property {KnowledgeRecord[]} records - Retrieved knowledge records
 * @property {'keyword'|'semantic'|'rag'|'hybrid'|null} retrievalMethod - Method used (nullable)
 * @property {number} totalResults - Total number of matching records
 * @property {'success'|'partial'|'error'|'no_results'} status
 * @property {string|null} errorMessage - Error description (nullable)
 * @property {string|null} timestamp - ISO timestamp (nullable)
 * @property {boolean} isDemoData - Whether this is mock data
 * @property {string|null} [safetyAlert] - Emergency red-flag safety warning
 * @property {Object|null} [syndromeAlert] - Clinical syndrome / potential condition alert
 */

/**
 * @typedef {Object} ResearchMetrics
 * @property {number|null} precisionAtK
 * @property {number|null} recallAtK
 * @property {number|null} mrr
 * @property {number|null} sourceAttributionAccuracy
 * @property {number|null} quantityFidelity
 * @property {number|null} unsupportedClaimRate
 * @property {string|null} evaluationDate
 * @property {boolean} hasData - Whether real evaluation data exists
 */

// Validation helpers
const DataModel = {
  /**
   * Creates a default empty RetrievalResponse
   */
  createEmptyResponse() {
    return {
      requestId: null,
      originalText: '',
      normalizedSymptoms: [],
      records: [],
      retrievalMethod: null,
      totalResults: 0,
      status: 'success',
      errorMessage: null,
      timestamp: null,
      isDemoData: false,
      safetyAlert: null,
      syndromeAlert: null,
    };
  },

  /**
   * Validates that a knowledge record has minimum required fields
   */
  isValidRecord(record) {
    return record && typeof record.id === 'string' && typeof record.commonName === 'string';
  },

  /**
   * Checks if a field value is present and non-empty
   */
  hasValue(value) {
    return value !== null && value !== undefined && value !== '';
  },

  /**
   * Formats a missing field message
   */
  missingFieldText(fieldName) {
    return `Not documented in available source records`;
  },

  /**
   * Returns quantity display status
   */
  getQuantityStatus(quantity) {
    if (!quantity) return 'missing';
    if (quantity.hasConflict) return 'conflict';
    if (!quantity.value) return 'missing';
    return 'available';
  },
};
