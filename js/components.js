/* ============================================================
   COMPONENTS — Reusable, accessible UI rendering functions
   Earthy Ayurveda theme, fast transitions, preserves test contracts
   ============================================================ */

const Components = {

  // ── Breadcrumbs ──
  breadcrumbs(items = []) {
    if (!items.length) return '';
    return `
      <div class="breadcrumbs-bar">
        <div class="container">
          <nav class="breadcrumbs" aria-label="Breadcrumb">
            ${items.map((item, idx) => {
      const isLast = idx === items.length - 1;
      const sep = idx > 0 ? `<span class="breadcrumb-sep" aria-hidden="true">${Icons.chevronRight}</span>` : '';
      if (isLast || !item.href) {
        return `${sep}<span class="breadcrumb-current" aria-current="page">${this.escape(item.label)}</span>`;
      }
      return `${sep}<a href="${this.escapeAttr(item.href)}" class="breadcrumb-link">${idx === 0 ? Icons.home : ''}<span>${this.escape(item.label)}</span></a>`;
    }).join('')}
          </nav>
        </div>
      </div>
    `;
  },

  // ── Symptom Form Workbench ──
  symptomPanel(options = {}) {
    const { showChips = true, initialText = '', chipsList = [], showPresets = false } = options;

    const presetsHtml = showPresets ? `
      <div class="presets-bar" aria-label="Example clinical presentations">
        <span class="presets-label">Try sample case:</span>
        <button type="button" class="preset-btn" data-preset="Yellowing of skin and eyes, dark urine, pale stools, fatigue and abdominal pain">Jaundice pattern</button>
        <button type="button" class="preset-btn" data-preset="High fever, severe body pain, retro-orbital headache, petechial rash">Dengue-like fever</button>
        <button type="button" class="preset-btn" data-preset="Nausea, vomiting, watery diarrhea and abdominal cramps">Gastroenteritis</button>
        <button type="button" class="preset-btn" data-preset="Unilateral throbbing headache, nausea, sensitivity to light">Migraine</button>
        <button type="button" class="preset-btn" data-preset="Dry cough and throat irritation for 4 days">Dry cough</button>
      </div>
    ` : '';

    const chipsHtml = showChips && chipsList.length > 0 ? `
      <div class="symptom-chips" role="group" aria-label="Common symptom suggestions">
        <div class="symptom-chips-header">
          <span class="symptom-chips-label">
            ${Icons.leaf} <span>Suggested symptoms (click to add)</span>
          </span>
          <span class="symptom-chips-hint">Click to toggle in description</span>
        </div>
        <div class="symptom-chips-list">
          ${chipsList.map(chip => `
            <button type="button" class="chip symptom-chip-btn" data-symptom="${this.escapeAttr(chip)}" aria-pressed="false">
              <span class="chip-icon-add" aria-hidden="true">+</span>
              <span class="chip-icon-active" aria-hidden="true" style="display:none;">${Icons.check}</span>
              <span class="chip-text">${this.escape(chip)}</span>
            </button>
          `).join('')}
        </div>
      </div>
    ` : '';

    return `
      <div class="symptom-panel" id="symptom-panel">
        <div class="symptom-panel-header">
          <h2 class="symptom-panel-title">Describe your symptoms</h2>
          <p class="symptom-panel-desc">Enter plain-language symptoms (supports English &amp; common Indian terms like <em>piliya</em>, <em>dast</em>, <em>badan dard</em>, or negations like <em>no fever</em>).</p>
        </div>
        ${presetsHtml}
        ${chipsHtml}
        <form id="symptom-form" novalidate>
          <div class="form-group">
            <div class="form-label">
              <label for="symptom-input" style="margin-bottom:0;">Symptom description</label>
              <button type="button" class="clear-input-btn" id="symptom-clear-btn" aria-label="Clear input text" style="${initialText ? '' : 'display:none;'}">
                ${Icons.x} <span>Clear</span>
              </button>
            </div>
            <textarea
              id="symptom-input"
              class="form-textarea"
              name="symptoms"
              rows="4"
              maxlength="500"
              placeholder="For example: I have a dry cough and throat irritation, no fever."
              aria-describedby="symptom-hint symptom-error symptom-char-count"
              required
              minlength="5"
            >${this.escape(initialText)}</textarea>
            <div id="symptom-error" class="form-error" role="alert" aria-live="polite" style="display:none;"></div>
            <div id="live-extract-preview" class="live-extract-preview" style="display:none;" aria-live="polite"></div>
            <div class="form-meta-row">
              <span id="symptom-hint" class="form-hint">Evaluated across 100 clinical conditions and 61 traditional monographs.</span>
              <span id="symptom-char-count" class="form-char-count" aria-live="polite">${initialText ? initialText.length : 0} / 500</span>
            </div>
          </div>
          <div class="symptom-actions">
            <button type="submit" class="btn btn-primary" id="symptom-submit-btn">
              ${Icons.search}
              <span>Find documented information</span>
            </button>
            <span class="symptom-shortcut-hint">Tip: Press Ctrl + Enter to submit</span>
          </div>
        </form>
      </div>
    `;
  },

  // ── Interactive Filter & Sort Toolbar ──
  filterToolbar(records = []) {
    const totalCount = records.length;
    const withQuantity = records.filter(r => r.quantity && r.quantity.value).length;
    const highRelevance = records.filter(r => r.relevanceScore !== null && r.relevanceScore >= 0.85).length;
    const withSafety = records.filter(r => r.safetyFindings && r.safetyFindings.length > 0).length;

    return `
      <div class="filter-toolbar" role="toolbar" aria-label="Filter and sort retrieved records">
        <div class="filter-group">
          <span class="filter-label">${Icons.filter} Filter:</span>
          <button type="button" class="filter-btn active" data-filter="all">
            <span>All</span>
            <span class="filter-count">${totalCount}</span>
          </button>
          ${highRelevance > 0 ? `
            <button type="button" class="filter-btn" data-filter="high-relevance">
              <span>High Match (&ge;85%)</span>
              <span class="filter-count">${highRelevance}</span>
            </button>
          ` : ''}
          ${withQuantity > 0 ? `
            <button type="button" class="filter-btn" data-filter="has-quantity">
              <span>Documented Dosage</span>
              <span class="filter-count">${withQuantity}</span>
            </button>
          ` : ''}
          ${withSafety > 0 ? `
            <button type="button" class="filter-btn" data-filter="has-safety">
              <span>Safety Notes</span>
              <span class="filter-count">${withSafety}</span>
            </button>
          ` : ''}
        </div>
        <div class="filter-group">
          <label for="results-sort-select" class="filter-label" style="margin-bottom:0;">Sort:</label>
          <select id="results-sort-select" class="form-select" aria-label="Sort retrieved remedies">
            <option value="relevance">Relevance (Default)</option>
            <option value="name">Common Name (A–Z)</option>
            <option value="sources">Most Sources</option>
          </select>
        </div>
      </div>
    `;
  },

  // ── Clinical Red-Flag Self-Screening Widget ──
  redFlagScreener() {
    return `
      <div class="red-flag-screener" id="red-flag-screener" role="region" aria-label="Emergency red-flag symptom screening">
        <div class="screener-header">
          ${Icons.shieldAlert}
          <span>Emergency Red-Flag Check</span>
        </div>
        <div class="screener-body">
          <p style="font-size: var(--text-xs); color: var(--text-secondary); margin-bottom: var(--space-3);">
            Check any severe symptoms present to verify whether urgent medical evaluation is needed:
          </p>
          <label class="screener-label">
            <input type="checkbox" class="screener-checkbox" data-symptom="breathing">
            <span>Difficulty breathing or severe shortness of breath</span>
          </label>
          <label class="screener-label">
            <input type="checkbox" class="screener-checkbox" data-symptom="fever">
            <span>Persistent high fever exceeding 102&deg;F (39&deg;C)</span>
          </label>
          <label class="screener-label">
            <input type="checkbox" class="screener-checkbox" data-symptom="chest">
            <span>Severe chest pain, pressure, or sudden dizziness</span>
          </label>
          <label class="screener-label">
            <input type="checkbox" class="screener-checkbox" data-symptom="bleeding">
            <span>Unexplained bleeding, confusion, or severe dehydration</span>
          </label>

          <div id="screener-status" class="screener-alert">
            <div class="notice" style="padding: var(--space-2) var(--space-3); font-size: var(--text-xs); margin-bottom:0;">
              <div class="notice-icon" style="width:16px; height:16px;">${Icons.check}</div>
              <div class="notice-content">No emergency red-flags selected. Continue reviewing clinical considerations carefully.</div>
            </div>
          </div>
        </div>
      </div>
    `;
  },

  // ── Clinical Syndrome / Disease Constellation Banner ──
  syndromeAlertBanner(syndromeAlert) {
    if (!syndromeAlert) return '';
    return `
      <section class="syndrome-alert-banner" role="alert" aria-live="assertive" aria-label="Clinical pattern alert">
        <div class="syndrome-header">
          <div class="syndrome-tag">
            <span class="syndrome-pulse-dot" aria-hidden="true"></span>
            <span>Clinical Pattern Detected &mdash; Physician Evaluation Advised</span>
          </div>
          <h2 class="syndrome-title">
            ${Icons.shieldAlert}
            <span>Possible Condition: ${this.escape(syndromeAlert.conditionName)}</span>
          </h2>
          ${syndromeAlert.ayurvedicCorrelation ? `
            <div class="syndrome-correlation">
              Classical Ayurvedic Correlate: <strong>${this.escape(syndromeAlert.ayurvedicCorrelation)}</strong>
            </div>
          ` : ''}
        </div>

        <div class="syndrome-body">
          <div class="syndrome-warning-callout">
            <div class="syndrome-warning-icon">${Icons.alertTriangle}</div>
            <div class="syndrome-warning-text">
              <p><strong>Clinical Warning:</strong> ${this.escape(syndromeAlert.clinicalWarning)}</p>
            </div>
          </div>

          <div class="syndrome-grid">
            <div class="syndrome-actions-col">
              <h3 class="syndrome-section-subtitle">
                ${Icons.alertCircle} Recommended Diagnostic Actions
              </h3>
              <ul class="syndrome-actions-list">
                ${(syndromeAlert.recommendedActions || []).map(action => `
                  <li>
                    <span class="action-check-icon">${Icons.check}</span>
                    <span>${this.escape(action)}</span>
                  </li>
                `).join('')}
              </ul>
            </div>

            <div class="syndrome-supportive-col">
              <h3 class="syndrome-section-subtitle">
                ${Icons.leaf} Supportive Care (Once Clinically Confirmed)
              </h3>
              <p class="syndrome-supportive-text">
                ${this.escape(syndromeAlert.supportiveHerbalGuidance)}
              </p>
              ${syndromeAlert.supportiveHerbs && syndromeAlert.supportiveHerbs.length > 0 ? `
                <div class="syndrome-herbs-list">
                  <span class="syndrome-herbs-label">Documented herbs:</span>
                  ${syndromeAlert.supportiveHerbs.map(herb => `
                    <span class="chip-supportive-herb">${Icons.leaf} <span>${this.escape(herb)}</span></span>
                  `).join('')}
                </div>
              ` : ''}
            </div>
          </div>

          <div class="syndrome-footer-note">
            ${Icons.info}
            <span><strong>Important:</strong> Never delay diagnostic testing or physician treatment for suspected acute illness. Traditional remedies below are educational references for discussion with a clinician.</span>
          </div>
        </div>
      </section>
    `;
  },

  // ── 100-Disease Weighted Differential Diagnosis Workbench ──
  differentialDiagnosisSection(differentials, primary, followUpQuestions, clinicalSummary) {
    if (!differentials || differentials.length === 0) return '';
    const topPrimary = primary || differentials[0];
    const candidateList = differentials.filter(d => d.diseaseId !== topPrimary.diseaseId).slice(0, 4);

    return `
      <section class="diff-diagnosis-section" aria-label="Differential Clinical Considerations">
        <div class="diff-header">
          <div class="diff-eyebrow">
            <span class="diff-badge-indicator">115-Disease Differential Engine</span>
            <span class="diff-meta">Multi-symptom weighted scoring</span>
          </div>
          <h2 class="diff-title">
            ${Icons.stethoscope}
            <span>Clinical Differential Considerations</span>
          </h2>
          ${clinicalSummary ? `<p class="diff-summary-text">${this.escape(clinicalSummary)}</p>` : ''}
        </div>

        <!-- Primary Clinical Consideration Card -->
        <div class="diff-primary-card">
          <div class="diff-card-top">
            <div class="diff-primary-heading">
              <div class="diff-badge-row">
                <span class="diff-rank-badge primary-rank">#1 Primary Consideration</span>
                <span class="diff-category-tag">${this.escape(topPrimary.diseaseCategory)}</span>
              </div>
              <h3 class="diff-disease-name">${this.escape(topPrimary.diseaseName)}</h3>
              ${topPrimary.ayurvedicClassification ? `
                <div class="diff-ayur-class">
                  Ayurvedic Classification: <strong>${this.escape(topPrimary.ayurvedicClassification)}</strong>
                </div>
              ` : ''}
            </div>
            <div class="diff-match-box">
              <div class="diff-match-score">${topPrimary.matchPercentage}%</div>
              <div class="diff-match-bar" aria-hidden="true">
                <div class="diff-match-bar-fill" style="width: ${Math.min(100, Math.max(0, topPrimary.matchPercentage))}%;"></div>
              </div>
              <div class="diff-match-tier ${(topPrimary.confidenceTier || 'moderate').toLowerCase().replace(/\s+/g, '-')}">${this.escape(topPrimary.confidenceTier || 'Match')}</div>
            </div>
          </div>

          <div class="diff-card-details">
            ${topPrimary.matchedSymptoms && topPrimary.matchedSymptoms.length > 0 ? `
              <div class="diff-detail-group">
                <h4 class="diff-subheading">Matched Symptoms</h4>
                <div class="diff-symptom-chips">
                  ${topPrimary.matchedSymptoms.map(s => `
                    <span class="chip-matched">${Icons.check} <span>${this.escape(s)}</span></span>
                  `).join('')}
                </div>
              </div>
            ` : ''}

            ${topPrimary.distinguishingFeatures ? `
              <div class="diff-detail-group">
                <h4 class="diff-subheading">Key Distinguishing Clinical Markers</h4>
                <p class="diff-text-callout">${this.escape(topPrimary.distinguishingFeatures)}</p>
              </div>
            ` : ''}

            <div class="diff-card-grid">
              <div class="diff-grid-col">
                <h4 class="diff-subheading">${Icons.book} Recommended Clinical Tests</h4>
                <ul class="diff-test-list">
                  ${(topPrimary.recommendedDiagnosticTests || []).map(test => `
                    <li><strong>${this.escape(test)}</strong></li>
                  `).join('')}
                </ul>
              </div>
              <div class="diff-grid-col">
                <h4 class="diff-subheading">${Icons.alertTriangle} Red-Flag Warning Signs</h4>
                <ul class="diff-warning-list">
                  ${(topPrimary.emergencyWarningSigns || []).map(sign => `
                    <li>${this.escape(sign)}</li>
                  `).join('')}
                </ul>
              </div>
            </div>
          </div>
        </div>

        <!-- Expandable Secondary Differential Candidates -->
        ${candidateList.length > 0 ? `
          <div class="diff-secondary-candidates">
            <h4 class="diff-section-subtitle">Other Conditions to Consider (Click to Inspect Markers &amp; Tests)</h4>
            <div class="diff-candidates-list">
              ${candidateList.map((cand, idx) => `
                <div class="diff-candidate-item">
                  <button
                    type="button"
                    class="diff-candidate-trigger"
                    aria-expanded="false"
                    aria-controls="diff-cand-${this.escapeAttr(cand.diseaseId)}"
                  >
                    <div class="diff-candidate-summary-left">
                      <span class="diff-rank-badge secondary-rank">#${idx + 2}</span>
                      <div>
                        <div class="diff-candidate-name">${this.escape(cand.diseaseName)}</div>
                        <div class="diff-candidate-cat">${this.escape(cand.diseaseCategory)} &bull; ${this.escape(cand.ayurvedicClassification || 'N/A')}</div>
                      </div>
                    </div>
                    <div class="diff-candidate-summary-right">
                      <span class="diff-candidate-score">${cand.matchPercentage}% match</span>
                      <span class="diff-candidate-chevron" aria-hidden="true">${Icons.chevronDown}</span>
                    </div>
                  </button>
                  <div class="diff-candidate-details" id="diff-cand-${this.escapeAttr(cand.diseaseId)}">
                    <div class="diff-candidate-details-inner">
                      <div class="diff-candidate-details-body">
                        ${cand.matchedSymptoms && cand.matchedSymptoms.length > 0 ? `
                          <div style="margin-bottom: var(--space-2);">
                            <strong>Matched:</strong> ${cand.matchedSymptoms.map(s => this.escape(s)).join(', ')}
                          </div>
                        ` : ''}
                        ${cand.distinguishingFeatures ? `
                          <p style="margin-bottom: var(--space-2);">${this.escape(cand.distinguishingFeatures)}</p>
                        ` : ''}
                        ${cand.recommendedDiagnosticTests && cand.recommendedDiagnosticTests.length > 0 ? `
                          <div>
                            <strong>Confirmation tests:</strong> ${cand.recommendedDiagnosticTests.slice(0, 3).map(t => this.escape(t)).join(', ')}
                          </div>
                        ` : ''}
                      </div>
                    </div>
                  </div>
                </div>
              `).join('')}
            </div>
          </div>
        ` : ''}

        <!-- Interactive Doctor Follow-up Checklist -->
        ${followUpQuestions && followUpQuestions.length > 0 ? `
          <div class="diff-followup-box">
            <div class="diff-followup-header">
              <h4 class="diff-followup-title">${Icons.info} Questions to Discuss With Your Doctor</h4>
              <button type="button" class="copy-btn js-copy-questions" data-questions="${this.escapeAttr(followUpQuestions.join('\n• '))}">
                ${Icons.copy} <span>Copy list</span>
              </button>
            </div>
            <ul class="diff-followup-checklist">
              ${followUpQuestions.map((q, i) => `
                <li>
                  <label class="diff-followup-check-label">
                    <input type="checkbox" id="fq-${i}" />
                    <span>${this.escape(q)}</span>
                  </label>
                </li>
              `).join('')}
            </ul>
          </div>
        ` : ''}
      </section>
    `;
  },

  // ── Loading State ──
  loadingState() {
    return `
      <div class="loading-state" aria-busy="true" aria-label="Loading results">
        <div class="container">
          <div style="max-width: 48rem; padding: var(--space-8) 0;">
            <div class="skeleton skeleton-title"></div>
            <div class="skeleton skeleton-line skeleton-line-medium"></div>
            <div class="skeleton skeleton-line skeleton-line-short" style="margin-bottom: var(--space-6);"></div>
            <div class="skeleton skeleton-block"></div>
            <div class="skeleton skeleton-block" style="height: 96px;"></div>
            <div class="skeleton skeleton-block" style="height: 96px;"></div>
          </div>
        </div>
      </div>
    `;
  },

  // ── Error State ──
  errorState(message, options = {}) {
    const { showRetry = true, retryLabel = 'Try again' } = options;
    return `
      <div class="error-state" role="alert">
        <div class="error-state-icon">${Icons.alertCircle}</div>
        <h3 class="error-state-title">Something went wrong</h3>
        <p class="error-state-desc">${this.escape(message)}</p>
        ${showRetry ? `<button class="btn btn-secondary" id="error-retry-btn">${this.escape(retryLabel)}</button>` : ''}
      </div>
    `;
  },

  // ── Empty / No Results State ──
  emptyState(options = {}) {
    const { title = 'No matching records found', description = 'Try rephrasing your symptoms or using different terms.' } = options;
    return `
      <div class="empty-state">
        <div class="empty-state-icon">${Icons.inbox}</div>
        <h3 class="empty-state-title">${this.escape(title)}</h3>
        <p class="empty-state-desc">${this.escape(description)}</p>
        <button class="btn btn-secondary" id="empty-back-btn">
          ${Icons.edit}
          <span>Refine your description</span>
        </button>
      </div>
    `;
  },

  // ── Demo Data Banner ──
  demoBanner() {
    return `
      <div class="notice notice-demo" role="status">
        <div class="notice-icon">${Icons.info}</div>
        <div class="notice-content">
          <span class="notice-title">Demo data active</span>
          Backend API could not be reached, so representative offline records are displayed.
        </div>
      </div>
    `;
  },

  // ── Prototype Notice ──
  prototypeNotice() {
    return `
      <div class="notice" role="note" style="margin-bottom:0;">
        <div class="notice-icon">${Icons.info}</div>
        <div class="notice-content">
          This research prototype organizes documented traditional uses. It does not diagnose medical conditions or replace advice from a qualified healthcare professional.
        </div>
      </div>
    `;
  },

  // ── Result Record Card ──
  resultRecord(record, index) {
    const quantityHtml = this._renderQuantity(record.quantity);
    const missingFields = this._getMissingFields(record);
    const hasQuantity = !!(record.quantity && record.quantity.value);
    const isHighRelevance = record.relevanceScore !== null && record.relevanceScore >= 0.85;
    const hasSafety = !!(record.safetyFindings && record.safetyFindings.length > 0);
    const scorePct = record.relevanceScore !== null ? Math.round(record.relevanceScore * 100) : 0;

    return `
      <article
        class="result-record"
        id="record-${this.escapeAttr(record.id)}"
        data-index="${index}"
        data-has-quantity="${hasQuantity}"
        data-high-relevance="${isHighRelevance}"
        data-has-safety="${hasSafety}"
        data-relevance="${scorePct}"
        data-name="${this.escapeAttr(record.commonName)}"
        data-sources-count="${record.sources.length}"
        aria-label="Result: ${this.escapeAttr(record.commonName)}"
      >
        <div class="result-record-header">
          <div class="result-record-names">
            <h3 class="result-record-common-name">${this.escape(record.commonName)}</h3>
            ${record.botanicalName ? `<p class="result-record-botanical">${this.escape(record.botanicalName)}</p>` : ''}
            ${record.sanskritName ? `<p class="result-record-sanskrit">Sanskrit: ${this.escape(record.sanskritName)}</p>` : ''}
          </div>
          ${record.relevanceScore !== null ? `
            <div class="relevance-meter" title="Semantic relevance match: ${scorePct}%">
              <div class="meter-track" aria-hidden="true">
                <div class="meter-fill" style="width: ${scorePct}%;"></div>
              </div>
              <span class="relevance-score-badge">${scorePct}% Match</span>
            </div>
          ` : ''}
        </div>

        <div class="result-record-body">
          <div class="result-record-grid">
            <div class="result-record-field">
              <div class="data-label">Plant part</div>
              <div class="data-value">${record.plantPart ? this.escape(record.plantPart) : `<span class="data-missing">${DataModel.missingFieldText('Plant part')}</span>`}</div>
            </div>
            <div class="result-record-field">
              <div class="data-label">Preparation</div>
              <div class="data-value">${record.preparationMethod ? this.escape(record.preparationMethod) : `<span class="data-missing">${DataModel.missingFieldText('Preparation method')}</span>`}</div>
            </div>
            <div class="result-record-field">
              <div class="data-label">Documented quantity</div>
              ${quantityHtml}
            </div>
          </div>

          ${record.traditionalUse ? `
            <div class="result-record-divider"></div>
            <div>
              <div class="data-label">Documented traditional use</div>
              <p class="result-record-traditional-use">${this.escape(record.traditionalUse)}</p>
            </div>
          ` : ''}

          ${record.ragExplanation ? `
            <div class="result-record-divider"></div>
            <div>
              <div class="evidence-generated-label">${Icons.bookOpen} Grounded clinical synthesis</div>
              <p class="result-record-traditional-use">${this.escape(record.ragExplanation)}</p>
            </div>
          ` : ''}

          ${missingFields.length > 0 ? `
            <div class="result-record-divider"></div>
            <div class="notice notice-warning" style="margin-top: var(--space-2);">
              <div class="notice-icon">${Icons.alertTriangle}</div>
              <div class="notice-content">
                <span class="notice-title">Incomplete source data</span>
                Not documented in current records: ${missingFields.join(', ')}.
              </div>
            </div>
          ` : ''}
        </div>

        <div class="result-record-footer">
          <div class="result-record-source-info">
            ${Icons.book}
            <span>${record.sources.length} source${record.sources.length !== 1 ? 's' : ''} referenced</span>
          </div>
          <div class="result-record-actions">
            <button class="btn btn-secondary btn-sm evidence-toggle-btn" data-record-id="${this.escapeAttr(record.id)}" aria-expanded="false" aria-controls="evidence-${this.escapeAttr(record.id)}">
              ${Icons.fileText}
              <span>View source record</span>
            </button>
            ${hasSafety ? `
              <button class="btn btn-secondary btn-sm safety-toggle-btn" data-record-id="${this.escapeAttr(record.id)}" aria-expanded="false" aria-controls="safety-${this.escapeAttr(record.id)}">
                ${Icons.shieldAlert}
                <span>Safety notes (${record.safetyFindings.length})</span>
              </button>
            ` : ''}
          </div>
        </div>

        <!-- Expandable Evidence Panel -->
        <div class="evidence-panel" id="evidence-${this.escapeAttr(record.id)}" role="region" aria-label="Evidence details for ${this.escapeAttr(record.commonName)}">
          <div class="evidence-panel-inner">
            <div class="evidence-panel-header">${Icons.fileText} Evidence &amp; source details</div>
            <div class="evidence-panel-body">
              ${record.sources.map(source => this.sourceCitation(source)).join('')}
            </div>
          </div>
        </div>

        <!-- Expandable Safety Panel -->
        ${hasSafety ? `
          <div class="evidence-panel" id="safety-${this.escapeAttr(record.id)}" role="region" aria-label="Safety information for ${this.escapeAttr(record.commonName)}">
            <div class="evidence-panel-inner">
              <div class="safety-header">${Icons.shieldAlert} Safety contraindications &amp; precautions</div>
              <div class="safety-body">
                ${record.safetyFindings.map(f => this.safetyItem(f)).join('')}
              </div>
            </div>
          </div>
        ` : ''}
      </article>
    `;
  },

  // ── Catalog Card for Remedy Explorer ──
  catalogCard(record) {
    const qtyStatus = DataModel.getQuantityStatus(record.quantity);
    const hasHighSafety = (record.safetyFindings || []).some(s => s.severity === 'high' || s.severity === 'medium');
    return `
      <article class="catalog-card" data-record-id="${this.escapeAttr(record.id)}">
        <div>
          <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:var(--space-2);">
            <h3 style="font-size: var(--text-h3); margin:0;">${this.escape(record.commonName)}</h3>
            ${record.relevanceScore !== null && record.relevanceScore !== undefined ? `
              <span class="badge badge-primary">${Math.round(record.relevanceScore * 100)}%</span>
            ` : ''}
          </div>
          ${record.botanicalName ? `<div class="result-record-botanical">${this.escape(record.botanicalName)}</div>` : ''}
          ${record.sanskritName ? `<div class="result-record-sanskrit">Sanskrit: ${this.escape(record.sanskritName)}</div>` : ''}
          <div class="catalog-card-meta">
            ${record.plantPart ? `<span class="badge badge-neutral">${this.escape(record.plantPart)}</span>` : ''}
            ${qtyStatus === 'available' ? `<span class="badge badge-primary">Dosage documented</span>` : `<span class="badge badge-neutral">Dosage unverified</span>`}
            ${hasHighSafety ? `<span class="badge badge-accent">${record.safetyFindings.length} safety note${record.safetyFindings.length !== 1 ? 's' : ''}</span>` : ''}
          </div>
          <p class="catalog-card-desc" style="margin-top: var(--space-3);">
            ${this.escape(record.traditionalUse || 'Traditional reference monograph.')}
          </p>
        </div>
        <div class="catalog-card-footer">
          <span style="font-size: var(--text-xs); color: var(--text-secondary);">
            ${(record.sources || []).length} source${(record.sources || []).length !== 1 ? 's' : ''}
          </span>
          <button type="button" class="btn btn-secondary btn-sm js-open-monograph" data-record-id="${this.escapeAttr(record.id)}">
            ${Icons.bookOpen} <span>Inspect monograph</span>
          </button>
        </div>
      </article>
    `;
  },

  // ── Source Citation with Interactive Copy ──
  sourceCitation(source) {
    const citationString = `${source.sourceTitle} — ${source.sourceOrganization}${source.recordId ? ' (' + source.recordId + ')' : ''}`;
    return `
      <div class="source-citation">
        <div class="source-main">
          <div class="source-title">${this.escape(source.sourceTitle)}</div>
          <div class="source-org">${this.escape(source.sourceOrganization)}</div>
          ${source.evidenceCategory ? `
            <div style="margin-top: var(--space-2);">
              <span class="data-label" style="display: inline;">Evidence type:</span>
              <span class="data-value" style="display: inline; font-weight: var(--weight-medium);">${this.escape(source.evidenceCategory)}</span>
            </div>
          ` : ''}
          ${source.supportingExcerpt ? `
            <div class="source-excerpt">${this.escape(source.supportingExcerpt)}</div>
          ` : `
            <div style="margin-top: var(--space-2); font-style: italic; color: var(--text-tertiary); font-size: var(--text-xs);">
              No supporting excerpt available in the current record.
            </div>
          `}
          <div style="display: flex; align-items: center; gap: var(--space-4); margin-top: var(--space-2); flex-wrap: wrap;">
            ${source.sourceUrl ? `
              <div class="source-link">
                <a href="${this.escapeAttr(source.sourceUrl)}" target="_blank" rel="noopener noreferrer">
                  View source record ${Icons.externalLink}
                </a>
              </div>
            ` : ''}
            ${source.recordId ? `
              <div style="font-size: var(--text-xxs); color: var(--text-tertiary); font-family: var(--font-mono);">
                ID: ${this.escape(source.recordId)}
              </div>
            ` : ''}
          </div>
        </div>
        <div class="source-actions">
          <button
            type="button"
            class="copy-btn js-copy-citation"
            data-citation="${this.escapeAttr(citationString)}"
            aria-label="Copy citation to clipboard"
          >
            ${Icons.copy}
            <span>Copy</span>
          </button>
        </div>
      </div>
    `;
  },

  // ── Safety Item ──
  safetyItem(finding) {
    const severityClass = `safety-severity-${finding.severity}`;
    const severityIcon = finding.severity === 'high' ? Icons.alertCircle :
      finding.severity === 'medium' ? Icons.alertTriangle :
        Icons.info;
    return `
      <div class="safety-item">
        <div class="${severityClass}" style="flex-shrink:0; margin-top: 2px;">${severityIcon}</div>
        <div>
          <div style="font-weight: var(--weight-semibold); color: var(--text-primary); margin-bottom: 2px;">
            ${this.escape(finding.category)}
          </div>
          <div>${this.escape(finding.description)}</div>
          ${finding.sourceAttribution ? `
            <div style="margin-top: 4px; font-size: var(--text-xxs); color: var(--text-tertiary);">
              Source: ${this.escape(finding.sourceAttribution)}
            </div>
          ` : ''}
        </div>
      </div>
    `;
  },

  // ── Quantity Rendering ──
  _renderQuantity(quantity) {
    const status = DataModel.getQuantityStatus(quantity);
    if (status === 'missing') {
      return `<div class="quantity-indicator quantity-missing">${DataModel.missingFieldText('Quantity')}</div>`;
    }
    if (status === 'conflict') {
      return `
        <div class="quantity-indicator quantity-conflict">
          ${Icons.alertTriangle}
          <span>Conflicting information across sources</span>
        </div>
        ${quantity.conflictingSources ? `
          <div style="margin-top: var(--space-2); font-size: var(--text-xs); color: var(--text-secondary);">
            ${quantity.conflictingSources.map(s => `<div>&bull; ${this.escape(s)}</div>`).join('')}
          </div>
        ` : ''}
      `;
    }
    return `<div class="quantity-indicator quantity-available">${Icons.check} ${this.escape(quantity.value)}${quantity.unit ? ' ' + this.escape(quantity.unit) : ''}</div>`;
  },

  // ── Missing Fields ──
  _getMissingFields(record) {
    const missing = [];
    if (!record.botanicalName) missing.push('Botanical name');
    if (!record.plantPart) missing.push('Plant part');
    if (!record.preparationMethod) missing.push('Preparation method');
    if (!record.quantity || !record.quantity.value) missing.push('Documented quantity');
    if (record.missingFields && record.missingFields.detailedSafetyProfile) {
      missing.push('Detailed safety profile');
    }
    return missing;
  },

  // ── Accordion (Smooth CSS Grid Collapse) ──
  accordion(id, title, content, defaultOpen = false) {
    return `
      <div class="accordion" id="accordion-${id}">
        <button type="button" class="accordion-trigger" aria-expanded="${defaultOpen}" aria-controls="accordion-content-${id}" id="accordion-btn-${id}">
          <span>${this.escape(title)}</span>
          <span class="accordion-icon" aria-hidden="true">${Icons.chevronDown}</span>
        </button>
        <div class="accordion-content ${defaultOpen ? 'open' : ''}" id="accordion-content-${id}" role="region" aria-labelledby="accordion-btn-${id}">
          <div class="accordion-inner">
            <div class="accordion-body">${content}</div>
          </div>
        </div>
      </div>
    `;
  },

  // ── Pipeline Step ──
  pipelineStep(number, title, description, status) {
    const statusBadge = this.statusBadge(status);
    return `
      <div class="pipeline-step">
        <div class="pipeline-number">${number}</div>
        <div class="pipeline-content">
          <div class="pipeline-title">
            <span>${this.escape(title)}</span>
            ${statusBadge}
          </div>
          <div class="pipeline-desc">${this.escape(description)}</div>
        </div>
      </div>
    `;
  },

  // ── Status Badge ──
  statusBadge(status) {
    const labels = { planned: 'Planned', 'in-dev': 'In Development', available: 'Active', completed: 'Active' };
    const classes = { planned: 'status-planned', 'in-dev': 'status-in-dev', available: 'status-available', completed: 'status-available' };
    return `<span class="status-badge ${classes[status] || 'status-planned'}">${labels[status] || this.escape(status)}</span>`;
  },

  // ── Metric Card (Supports animated progress bar) ──
  metricCard(label, value, hasData, options = {}) {
    const { pct = null, isAccent = false, subtitle = null } = options;
    return `
      <div class="metric-card">
        <div class="metric-label">${this.escape(label)}</div>
        ${hasData && value !== null
        ? `<div class="metric-value">${this.escape(String(value))}</div>`
        : `<div class="metric-pending">Awaiting evaluation</div>`
      }
        ${subtitle ? `<div style="font-size:11px; color:var(--text-tertiary); margin-top:4px;">${this.escape(subtitle)}</div>` : ''}
        ${hasData && pct !== null ? `
          <div class="metric-bar-track" aria-hidden="true">
            <div class="metric-bar-fill ${isAccent ? 'is-accent' : ''}" style="width:${Math.max(2, Math.min(100, pct))}%;"></div>
          </div>
        ` : ''}
      </div>
    `;
  },

  // ── Normalized Symptom Chip ──
  symptomLabel(symptom) {
    const negClass = symptom.negated ? 'negated' : '';
    return `
      <span class="chip chip-symptom ${negClass}" title="${symptom.standardizedTerm ? this.escapeAttr(symptom.standardizedTerm) : ''}">
        ${symptom.negated ? '<span>No</span> ' : ''}${this.escape(symptom.label)}
        ${symptom.standardizedTerm ? `<span style="font-size: var(--text-xxs); color: var(--color-green-700); font-weight: var(--weight-regular);">(${this.escape(symptom.standardizedTerm)})</span>` : ''}
      </span>
    `;
  },

  // ── Process Step ──
  processStep(number, title, description) {
    return `
      <div class="process-step">
        <div class="step-number" aria-hidden="true">${number}</div>
        <div class="step-content">
          <h3 class="step-title">${this.escape(title)}</h3>
          <p class="step-desc">${this.escape(description)}</p>
        </div>
      </div>
    `;
  },

  // ── Utility: Escape HTML ──
  escape(str) {
    if (str === null || str === undefined) return '';
    const div = document.createElement('div');
    div.textContent = String(str);
    return div.innerHTML;
  },

  escapeAttr(str) {
    if (str === null || str === undefined) return '';
    return String(str).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/'/g, '&#39;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  },
};
