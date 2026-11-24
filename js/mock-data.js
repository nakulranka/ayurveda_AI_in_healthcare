/* ============================================================
   MOCK DATA — Clearly labeled demo data for frontend development
   All data is representative and sourced from publicly documented
   Ayurvedic knowledge bases. No fabricated clinical claims.
   ============================================================ */

const MOCK_SYMPTOM_CHIPS = [
  'Cough',
  'Sore throat',
  'Headache',
  'Indigestion',
  'Skin irritation',
  'Joint pain',
  'Cold symptoms',
  'Fatigue',
  'Fever',
  'Nausea',
];

const MOCK_RESPONSES = {
  // Response for cough/throat symptoms
  'cough-throat': {
    requestId: 'demo-req-001',
    originalText: 'I have a dry cough and throat irritation',
    normalizedSymptoms: [
      { label: 'Dry cough', standardizedTerm: 'Kasa (Vataja)', confidence: null },
      { label: 'Throat irritation', standardizedTerm: 'Kanthashula', confidence: null },
    ],
    records: [
      {
        id: 'rec-001',
        commonName: 'Tulsi (Holy Basil)',
        botanicalName: 'Ocimum tenuiflorum',
        sanskritName: 'Tulasi',
        plantPart: 'Leaves',
        traditionalUse: 'Tulsi leaves have been traditionally used in Ayurveda as a decoction for relief from cough and respiratory discomfort. Classical texts describe Tulsi as beneficial for Kasa (cough) and Shwasa (respiratory conditions).',
        preparationMethod: 'Prepare a decoction by boiling 8–10 fresh leaves in 200 ml water until reduced to half. May be taken with honey.',
        quantity: {
          value: '8–10 leaves per 200 ml water',
          unit: 'leaves / ml',
          isFromSource: true,
          hasConflict: false,
          conflictingSources: [],
          conflictDetails: null,
        },
        sources: [
          {
            sourceTitle: 'IMPPAT 2.0 — Indian Medicinal Plants, Phytochemistry and Therapeutics',
            sourceOrganization: 'Institute of Mathematical Sciences (IMSc), Chennai',
            sourceUrl: 'https://cb.imsc.res.in/imppat/',
            recordId: 'IMPPAT-OCT-001',
            supportingExcerpt: 'Ocimum tenuiflorum (Tulsi) — documented traditional use in respiratory conditions including cough (Kasa) and bronchitis.',
            evidenceCategory: 'Traditional text / Ethnobotanical database',
            sourceType: 'Database',
          },
          {
            sourceTitle: 'Database on Medicinal Plants — CCRAS',
            sourceOrganization: 'Central Council for Research in Ayurvedic Sciences',
            sourceUrl: 'https://ccras.nic.in/',
            recordId: null,
            supportingExcerpt: 'Tulasi (Ocimum sanctum) — Kasa, Shwasa, Pratishyaya. Parts used: Patra (leaves). Actions: Kapha-Vata shamaka.',
            evidenceCategory: 'Ayurvedic pharmacopoeia reference',
            sourceType: 'Government database',
          },
        ],
        safetyFindings: [
          {
            severity: 'low',
            category: 'General caution',
            description: 'Tulsi may have mild blood-thinning properties. Consult a healthcare professional if taking anticoagulant medications.',
            sourceAttribution: 'CCRAS safety monograph',
          },
          {
            severity: 'info',
            category: 'Usage note',
            description: 'Generally considered safe for short-term use as a food-grade herb in traditional preparations.',
            sourceAttribution: 'AYUSH safety guidelines',
          },
        ],
        relevanceScore: null,
        ragExplanation: null,
        ragExplanationIsGenerated: false,
        missingFields: null,
      },
      {
        id: 'rec-002',
        commonName: 'Yashtimadhu (Licorice)',
        botanicalName: 'Glycyrrhiza glabra',
        sanskritName: 'Yashtimadhu / Madhuyashti',
        plantPart: 'Root',
        traditionalUse: 'Yashtimadhu root has been used traditionally as a demulcent and expectorant in Ayurveda. It is described in classical texts for Kasa (cough) and Kantharoga (throat disorders). The root is considered Vata-Pitta shamaka.',
        preparationMethod: 'Root powder may be taken with warm water or honey as a fine powder (churna), or used as a decoction.',
        quantity: {
          value: null,
          unit: null,
          isFromSource: false,
          hasConflict: true,
          conflictingSources: ['CCRAS recommends 3–6 g powder', 'IMPPAT references list 1–3 g'],
          conflictDetails: 'Different sources document different quantity ranges for Yashtimadhu churna. The quantities listed here reflect the range found across sources without averaging.',
        },
        sources: [
          {
            sourceTitle: 'IMPPAT 2.0 — Indian Medicinal Plants, Phytochemistry and Therapeutics',
            sourceOrganization: 'Institute of Mathematical Sciences (IMSc), Chennai',
            sourceUrl: 'https://cb.imsc.res.in/imppat/',
            recordId: 'IMPPAT-GLY-001',
            supportingExcerpt: 'Glycyrrhiza glabra — traditional use documented for respiratory conditions. Contains glycyrrhizin.',
            evidenceCategory: 'Ethnobotanical database',
            sourceType: 'Database',
          },
        ],
        safetyFindings: [
          {
            severity: 'medium',
            category: 'Contraindication',
            description: 'Prolonged or excessive use of licorice root may affect blood pressure and potassium levels. Not recommended for individuals with hypertension, kidney disease, or those taking corticosteroids.',
            sourceAttribution: 'CCRAS contraindication notes; WHO monograph',
          },
          {
            severity: 'medium',
            category: 'Quantity conflict',
            description: 'Different sources document different quantity ranges (1–3 g vs. 3–6 g). Specific dosing should be determined by a qualified practitioner.',
            sourceAttribution: 'Multiple source records',
          },
          {
            severity: 'high',
            category: 'Pregnancy caution',
            description: 'Use during pregnancy is generally discouraged in traditional and modern safety references.',
            sourceAttribution: 'AYUSH safety guidelines',
          },
        ],
        relevanceScore: null,
        ragExplanation: null,
        ragExplanationIsGenerated: false,
        missingFields: { preparationQuantity: true },
      },
      {
        id: 'rec-003',
        commonName: 'Honey with Ginger',
        botanicalName: 'Zingiber officinale (Ginger)',
        sanskritName: 'Ardrakam (fresh) / Shunthi (dry)',
        plantPart: 'Rhizome',
        traditionalUse: 'A traditional combination used in Ayurvedic home care for soothing throat irritation and easing cough. Ginger (Ardraka) is described as Kapha-Vata shamaka. Combined with honey (Madhu), it is traditionally administered for Kasa and Pratishyaya (cold).',
        preparationMethod: 'Extract fresh ginger juice, mix with equal quantity of honey. Take in small amounts (about a teaspoon).',
        quantity: {
          value: 'Approximately 1 teaspoon of each (ginger juice and honey)',
          unit: 'teaspoon',
          isFromSource: true,
          hasConflict: false,
          conflictingSources: [],
          conflictDetails: null,
        },
        sources: [
          {
            sourceTitle: 'AYUSH Research Portal — Traditional Formulations',
            sourceOrganization: 'Ministry of AYUSH, Government of India',
            sourceUrl: 'https://ayushportal.nic.in/',
            recordId: null,
            supportingExcerpt: null,
            evidenceCategory: 'Traditional formulation reference',
            sourceType: 'Government portal',
          },
        ],
        safetyFindings: [
          {
            severity: 'low',
            category: 'General caution',
            description: 'Ginger may cause mild gastric discomfort in some individuals. Honey should not be given to children under 1 year of age.',
            sourceAttribution: 'General safety guidelines',
          },
          {
            severity: 'info',
            category: 'Missing safety data',
            description: 'Comprehensive interaction data is not available in the current knowledge base for this combination.',
            sourceAttribution: null,
          },
        ],
        relevanceScore: null,
        ragExplanation: null,
        ragExplanationIsGenerated: false,
        missingFields: { detailedSafetyProfile: true },
      },
    ],
    retrievalMethod: null,
    totalResults: 3,
    status: 'success',
    errorMessage: null,
    timestamp: new Date().toISOString(),
    isDemoData: true,
  },

  // Response for indigestion symptoms
  'indigestion': {
    requestId: 'demo-req-002',
    originalText: 'I have been experiencing indigestion and bloating after meals',
    normalizedSymptoms: [
      { label: 'Indigestion', standardizedTerm: 'Ajirna', confidence: null },
      { label: 'Bloating', standardizedTerm: 'Adhmana', confidence: null },
    ],
    records: [
      {
        id: 'rec-004',
        commonName: 'Ajwain (Carom seeds)',
        botanicalName: 'Trachyspermum ammi',
        sanskritName: 'Yavani',
        plantPart: 'Seeds / Fruits',
        traditionalUse: 'Ajwain seeds have been traditionally used in Ayurveda for digestive complaints including Ajirna (indigestion), Adhmana (bloating), and Shula (abdominal discomfort). They are considered Deepana (appetizer) and Pachana (digestive).',
        preparationMethod: 'Chew a small quantity of seeds with warm water after meals, or prepare a decoction by boiling seeds in water.',
        quantity: {
          value: '1–3 g of seeds',
          unit: 'grams',
          isFromSource: true,
          hasConflict: false,
          conflictingSources: [],
          conflictDetails: null,
        },
        sources: [
          {
            sourceTitle: 'IMPPAT 2.0 — Indian Medicinal Plants, Phytochemistry and Therapeutics',
            sourceOrganization: 'Institute of Mathematical Sciences (IMSc), Chennai',
            sourceUrl: 'https://cb.imsc.res.in/imppat/',
            recordId: 'IMPPAT-TRA-001',
            supportingExcerpt: 'Trachyspermum ammi — traditional use for digestive disorders, flatulence, and colic. Contains thymol.',
            evidenceCategory: 'Ethnobotanical database',
            sourceType: 'Database',
          },
        ],
        safetyFindings: [
          {
            severity: 'low',
            category: 'General caution',
            description: 'Generally considered safe in culinary amounts. Excessive consumption may cause acidity.',
            sourceAttribution: 'Traditional safety knowledge',
          },
        ],
        relevanceScore: null,
        ragExplanation: null,
        ragExplanationIsGenerated: false,
        missingFields: null,
      },
      {
        id: 'rec-005',
        commonName: 'Jeera (Cumin)',
        botanicalName: 'Cuminum cyminum',
        sanskritName: 'Jiraka',
        plantPart: 'Seeds',
        traditionalUse: 'Cumin seeds are described in Ayurvedic texts as Deepana and Pachana, traditionally used for improving digestion and relieving bloating. Classical texts mention Jiraka for Agni Mandya (weak digestive fire).',
        preparationMethod: 'Dry roast seeds lightly, powder, and mix with warm water. Alternatively, boil whole seeds in water as a decoction (Jiraka Kashaya).',
        quantity: {
          value: null,
          unit: null,
          isFromSource: false,
          hasConflict: false,
          conflictingSources: [],
          conflictDetails: null,
        },
        sources: [
          {
            sourceTitle: 'Database on Medicinal Plants — CCRAS',
            sourceOrganization: 'Central Council for Research in Ayurvedic Sciences',
            sourceUrl: 'https://ccras.nic.in/',
            recordId: null,
            supportingExcerpt: 'Jiraka (Cuminum cyminum) — Deepaniya, Pachaniya. Used in Ajirna, Atisara, Grahani.',
            evidenceCategory: 'Ayurvedic pharmacopoeia reference',
            sourceType: 'Government database',
          },
        ],
        safetyFindings: [
          {
            severity: 'info',
            category: 'Missing safety data',
            description: 'Detailed safety and interaction data is not available in the current knowledge base for therapeutic doses.',
            sourceAttribution: null,
          },
        ],
        relevanceScore: null,
        ragExplanation: null,
        ragExplanationIsGenerated: false,
        missingFields: { quantity: true, detailedSafetyProfile: true },
      },
    ],
    retrievalMethod: null,
    totalResults: 2,
    status: 'success',
    errorMessage: null,
    timestamp: new Date().toISOString(),
    isDemoData: true,
  },

  // No results response
  'no-results': {
    requestId: 'demo-req-003',
    originalText: '',
    normalizedSymptoms: [],
    records: [],
    retrievalMethod: null,
    totalResults: 0,
    status: 'no_results',
    errorMessage: null,
    timestamp: new Date().toISOString(),
    isDemoData: true,
  },

  // Error response
  'error': {
    requestId: 'demo-req-err',
    originalText: '',
    normalizedSymptoms: [],
    records: [],
    retrievalMethod: null,
    totalResults: 0,
    status: 'error',
    errorMessage: 'The retrieval service is currently unavailable. Please try again later.',
    timestamp: new Date().toISOString(),
    isDemoData: true,
  },
};

/**
 * Selects mock response based on user input keywords
 */
function selectMockResponse(inputText) {
  const lower = inputText.toLowerCase();
  if (lower.includes('cough') || lower.includes('throat') || lower.includes('cold') || lower.includes('fever')) {
    return JSON.parse(JSON.stringify(MOCK_RESPONSES['cough-throat']));
  }
  if (lower.includes('digest') || lower.includes('bloat') || lower.includes('stomach') || lower.includes('nausea') || lower.includes('indigestion')) {
    return JSON.parse(JSON.stringify(MOCK_RESPONSES['indigestion']));
  }
  // For any other query, return the cough-throat response with modified text
  const response = JSON.parse(JSON.stringify(MOCK_RESPONSES['cough-throat']));
  response.originalText = inputText;
  response.normalizedSymptoms = [{ label: inputText.substring(0, 40), standardizedTerm: null, confidence: null }];
  return response;
}
