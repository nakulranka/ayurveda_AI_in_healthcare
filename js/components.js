/* ============================================================
   COMPONENTS — Reusable rendering functions
   Palette: #2a90b8 (Cerulean Primary), #badeed (Powder Blue), #f56477 (Coral Accent)
   Strictly NO gradients, solid surfaces, restrained shadows (max 2 types)
   ============================================================ */

const Components = {

  // ── Symptom Form ──
  symptomPanel(options = {}) {
    const { showChips = true, initialText = '', chipsList = [] } = options;
    const chipsHtml = showChips && chipsList.length > 0 ? `
      <div class="symptom-chips" role="group" aria-label="Common symptom suggestions">
        <div class="symptom-chips-header">
          <span class="symptom-chips-label">
            ${Icons.sparkles} <span>Suggested symptoms (click to add):</span>
          </span>
          <span class="symptom-chips-hint">Click any symptom to add to description</span>
        </div>
        <div class="symptom-chips-list">
          ${chipsList.map(chip => `
            <button type="button" class="chip symptom-chip-btn" data-symptom="${this.escapeAttr(chip)}"
                    aria-pressed="false">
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
          <p class="symptom-panel-desc">Enter a natural-language description of what you are experiencing.</p>
        </div>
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
              placeholder="For example, I have a dry cough and throat irritation."
              aria-describedby="symptom-hint symptom-error symptom-char-count"
              required
              minlength="5"
            >${this.escape(initialText)}</textarea>
            <div id="symptom-error" class="form-error" role="alert" aria-live="polite" style="display:none;"></div>
            <div class="form-meta-row">
              <span id="symptom-hint" class="form-hint">Describe what you are feeling. Plain language will be matched against documented Ayurvedic records.</span>
              <span id="symptom-char-count" class="form-char-count" aria-live="polite">${initialText ? initialText.length : 0} / 500</span>
            </div>
          </div>
          <div class="symptom-actions">
            <button type="submit" class="btn btn-primary" id="symptom-submit-btn">
              ${Icons.search}
              <span>Find documented information</span>
            </button>
          </div>
          <div class="symptom-post-info">
            ${Icons.info}
            <span>Your description will be matched against documented Ayurvedic knowledge records. Results include source attributions and safety information.</span>
          </div>
        </form>
      </div>
    `;
  },

  // ── Interactive Filter Toolbar ──
  filterToolbar(records = []) {
    const totalCount = records.length;
    const withQuantity = records.filter(r => r.quantity && r.quantity.value).length;
    const highRelevance = records.filter(r => r.relevanceScore !== null && r.relevanceScore >= 0.85).length;

    return `
      <div class="filter-toolbar" role="toolbar" aria-label="Filter retrieved records">
        <span class="filter-label">${Icons.filter} Filter records:</span>
        <button type="button" class="filter-btn active" data-filter="all">
          <span>All Remedies</span>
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
          <p style="font-size: var(--text-xs); color: var(--text-secondary); margin-bottom: var(--space-3); line-height: 1.5;">
            Select any severe symptoms present to verify if urgent clinical care is required:
          </p>
          <label class="screener-label">
            <input type="checkbox" class="screener-checkbox" data-symptom="breathing">
            <span>Difficulty breathing or severe shortness of breath</span>
          </label>
          <label class="screener-label">
            <input type="checkbox" class="screener-checkbox" data-symptom="fever">
            <span>High persistent fever exceeding 102°F (39°C)</span>
          </label>
          <label class="screener-label">
            <input type="checkbox" class="screener-checkbox" data-symptom="chest">
            <span>Severe chest pain, pressure, or sudden dizziness</span>
          </label>

          <div id="screener-status" class="screener-alert">
            <div class="notice notice-info" style="padding: var(--space-3) var(--space-4); font-size: var(--text-xs);">
              <div class="notice-icon" style="width:16px; height:16px;">${Icons.check}</div>
              <div class="notice-content">No emergency red-flags selected. Suitable for reviewing documented mild home comforts.</div>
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
            <span>CLINICAL PATTERN DETECTED — DOCTOR CONSULTATION REQUIRED</span>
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
                ${Icons.alertCircle} Recommended Diagnostic Actions:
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
                ${Icons.leaf} Supportive Home Remedies (If Clinically Confirmed):
              </h3>
              <p class="syndrome-supportive-text">
                ${this.escape(syndromeAlert.supportiveHerbalGuidance)}
              </p>
              ${syndromeAlert.supportiveHerbs && syndromeAlert.supportiveHerbs.length > 0 ? `
                <div class="syndrome-herbs-list">
                  <span class="syndrome-herbs-label">Documented supportive herbs:</span>
                  ${syndromeAlert.supportiveHerbs.map(herb => `
                    <span class="chip chip-supportive-herb">
                      ${Icons.leaf} <span>${this.escape(herb)}</span>
                    </span>
                  `).join('')}
                </div>
              ` : ''}
            </div>
          </div>

          <div class="syndrome-footer-note">
            ${Icons.info}
            <span><strong>Important:</strong> Never delay or bypass medical tests or physician treatment for suspected acute conditions. The remedies listed below are presented strictly as supportive educational information to be discussed with your physician once clinical diagnosis is established.</span>
          </div>
        </div>
      </section>
    `;
  },

  // ── 100-Disease Weighted Differential Diagnosis Engine Section ──
  differentialDiagnosisSection(differentials, primary, followUpQuestions, clinicalSummary) {
    if (!differentials || differentials.length === 0) return '';
    const topPrimary = primary || differentials[0];
    const candidateList = differentials.filter(d => d.diseaseId !== topPrimary.diseaseId).slice(0, 4);

    return `
      <section class="diff-diagnosis-section" aria-label="Differential Clinical Considerations">
        <div class="diff-header">
          <div class="diff-eyebrow">
            <span class="diff-badge-indicator">100-DISEASE CLINICAL DIFFERENTIAL ENGINE</span>
            <span class="diff-meta">Multi-Symptom Probabilistic Matching</span>
          </div>
          <h2 class="diff-title">
            ${Icons.fileText}
            <span>Clinical Differential Diagnoses</span>
          </h2>
          ${clinicalSummary ? `
            <p class="diff-summary-text">${this.escape(clinicalSummary)}</p>
          ` : ''}
        </div>

        <!-- Primary Clinical Consideration Card -->
        <div class="diff-primary-card">
          <div class="diff-card-top">
            <div class="diff-primary-heading">
              <div class="diff-badge-row">
                <span class="diff-rank-badge primary-rank">#1 Primary Clinical Suspicion</span>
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
              <div class="diff-match-tier ${(topPrimary.confidenceTier || 'moderate').toLowerCase().replace(/\s+/g, '-')}">${this.escape(topPrimary.confidenceTier || 'Match')}</div>
            </div>
          </div>

          <div class="diff-card-details">
            <!-- Matched Symptoms -->
            <div class="diff-detail-group">
              <h4 class="diff-subheading">Matched Symptoms from Your Description:</h4>
              <div class="diff-symptom-chips">
                ${(topPrimary.matchedSymptoms || []).map(s => `
                  <span class="chip chip-matched">${Icons.check} <span>${this.escape(s)}</span></span>
                `).join('')}
              </div>
            </div>

            <!-- Distinguishing Features -->
            ${topPrimary.distinguishingFeatures ? `
              <div class="diff-detail-group">
                <h4 class="diff-subheading">Key Distinguishing Clinical Markers:</h4>
                <p class="diff-text-callout">${this.escape(topPrimary.distinguishingFeatures)}</p>
              </div>
            ` : ''}

            <div class="diff-card-grid">
              <!-- Recommended Diagnostic Tests -->
              <div class="diff-grid-col">
                <h4 class="diff-subheading">${Icons.book} Recommended Doctor Tests:</h4>
                <ul class="diff-test-list">
                  ${(topPrimary.recommendedDiagnosticTests || []).map(test => `
                    <li><strong>${this.escape(test)}</strong></li>
                  `).join('')}
                </ul>
              </div>

              <!-- Emergency Warning Signs -->
              <div class="diff-grid-col">
                <h4 class="diff-subheading text-warning">${Icons.alertTriangle} Red-Flag Emergency Signs:</h4>
                <ul class="diff-warning-list">
                  ${(topPrimary.emergencyWarningSigns || []).map(sign => `
                    <li>${this.escape(sign)}</li>
                  `).join('')}
                </ul>
              </div>
            </div>
          </div>
        </div>

        <!-- Secondary Differential Candidates -->
        ${candidateList.length > 0 ? `
          <div class="diff-secondary-candidates">
            <h4 class="diff-section-subtitle">Alternative Differential Diagnoses to Rule Out:</h4>
            <div class="diff-candidates-grid">
              ${candidateList.map((cand, idx) => `
                <div class="diff-candidate-card">
                  <div class="diff-candidate-header">
                    <span class="diff-rank-badge secondary-rank">#${idx + 2} Differential</span>
                    <span class="diff-candidate-score">${cand.matchPercentage}% match</span>
                  </div>
                  <h5 class="diff-candidate-name">${this.escape(cand.diseaseName)}</h5>
                  <div class="diff-candidate-meta">
                    <span class="diff-candidate-cat">${this.escape(cand.diseaseCategory)}</span>
                  </div>
                  <div class="diff-candidate-ayur">
                    Ayurveda: <em>${this.escape(cand.ayurvedicClassification || 'N/A')}</em>
                  </div>
                  ${cand.distinguishingFeatures ? `
                    <p class="diff-candidate-desc">${this.escape(cand.distinguishingFeatures)}</p>
                  ` : ''}
                  <div class="diff-candidate-tests">
                    <span class="diff-tests-label">Confirmation tests:</span>
                    <span>${(cand.recommendedDiagnosticTests || []).slice(0, 2).map(t => this.escape(t)).join(', ')}</span>
                  </div>
                </div>
              `).join('')}
            </div>
          </div>
        ` : ''}

        <!-- Follow-up Questions for Physician Alignment -->
        ${followUpQuestions && followUpQuestions.length > 0 ? `
          <div class="diff-followup-box">
            <div class="diff-followup-icon">${Icons.info}</div>
            <div class="diff-followup-content">
              <h4 class="diff-followup-title">Clinically Guided Follow-up Questions (Discuss with Your Doctor):</h4>
              <ul class="diff-followup-list">
                ${followUpQuestions.map(q => `
                  <li>${this.escape(q)}</li>
                `).join('')}
              </ul>
            </div>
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
          <div style="max-width: 42rem; padding: var(--space-10) 0;">
            <div class="skeleton skeleton-title"></div>
            <div class="skeleton skeleton-line skeleton-line-medium"></div>
            <div class="skeleton skeleton-line skeleton-line-short" style="margin-bottom: var(--space-8);"></div>
            <div class="skeleton skeleton-block"></div>
            <div class="skeleton skeleton-block" style="height: 80px;"></div>
            <div class="skeleton skeleton-block" style="height: 80px;"></div>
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
        ${showRetry ? `<button class="btn btn-secondary" id="error-retry-btn">${retryLabel}</button>` : ''}
      </div>
    `;
  },

  // ── Service Unavailable State ──
  serviceUnavailable() {
    return `
      <div class="error-state">
        <div class="error-state-icon">${Icons.wifiOff}</div>
        <h3 class="error-state-title">Service not connected</h3>
        <p class="error-state-desc">The retrieval service is not currently available. Results shown use clearly labeled demonstration data.</p>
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
          <span class="notice-title">Demo data</span>
          <span>Results below use clearly labeled demonstration data. When the backend service is connected, real retrieval results will replace this data.</span>
        </div>
      </div>
    `;
  },

  // ── Prototype Notice ──
  prototypeNotice() {
    return `
      <div class="notice notice-info" role="note">
        <div class="notice-icon">${Icons.info}</div>
        <div class="notice-content">
          This is a research prototype that provides information about documented traditional uses.
          It does not diagnose conditions or replace advice from a qualified healthcare professional.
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

    return `
      <article
        class="result-record"
        id="record-${record.id}"
        data-has-quantity="${hasQuantity}"
        data-high-relevance="${isHighRelevance}"
        aria-label="Result: ${this.escapeAttr(record.commonName)}"
      >
        <div class="result-record-header">
          <div class="result-record-names">
            <h3 class="result-record-common-name">${this.escape(record.commonName)}</h3>
            ${record.botanicalName ? `<p class="result-record-botanical">${this.escape(record.botanicalName)}</p>` : ''}
            ${record.sanskritName ? `<p class="result-record-sanskrit">Sanskrit: ${this.escape(record.sanskritName)}</p>` : ''}
          </div>
          ${record.relevanceScore !== null ? `
            <div class="relevance-meter" title="Semantic relevance match: ${(record.relevanceScore * 100).toFixed(0)}%">
              <div class="meter-track" aria-hidden="true">
                <div class="meter-fill" style="width: ${(record.relevanceScore * 100).toFixed(0)}%;"></div>
              </div>
              <span class="relevance-score-badge">${(record.relevanceScore * 100).toFixed(0)}% Match</span>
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
              <div class="evidence-generated-label">${Icons.sparkles} Generated explanation</div>
              <p class="result-record-traditional-use">${this.escape(record.ragExplanation)}</p>
            </div>
          ` : ''}

          ${missingFields.length > 0 ? `
            <div class="result-record-divider"></div>
            <div class="notice notice-warning" style="margin-top: var(--space-2);">
              <div class="notice-icon">${Icons.alertTriangle}</div>
              <div class="notice-content">
                <span class="notice-title">Incomplete record</span>
                <span>The following information is not available in the current source records: ${missingFields.join(', ')}.</span>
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
            <button class="btn btn-secondary btn-sm evidence-toggle-btn" data-record-id="${record.id}" aria-expanded="false" aria-controls="evidence-${record.id}">
              ${Icons.fileText}
              <span>View source record</span>
            </button>
            ${record.safetyFindings.length > 0 ? `
              <button class="btn btn-secondary btn-sm safety-toggle-btn" data-record-id="${record.id}" aria-expanded="false" aria-controls="safety-${record.id}">
                ${Icons.shieldAlert}
                <span>Safety notes (${record.safetyFindings.length})</span>
              </button>
            ` : ''}
          </div>
        </div>

        <!-- Evidence Details Panel -->
        <div class="evidence-panel" id="evidence-${record.id}" role="region" aria-label="Evidence details for ${this.escapeAttr(record.commonName)}">
          <div class="evidence-panel-header">${Icons.fileText} Evidence &amp; source details</div>
          <div class="evidence-panel-body">
            ${record.sources.map(source => this.sourceCitation(source)).join('')}
          </div>
        </div>

        <!-- Safety Panel -->
        ${record.safetyFindings.length > 0 ? `
          <div class="evidence-panel" id="safety-${record.id}" role="region" aria-label="Safety information for ${this.escapeAttr(record.commonName)}">
            <div class="safety-header">${Icons.shieldAlert} Safety contraindications &amp; precautions</div>
            <div class="safety-body">
              ${record.safetyFindings.map(f => this.safetyItem(f)).join('')}
            </div>
          </div>
        ` : ''}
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
            <div style="margin-top: var(--space-2); font-style: italic; color: var(--color-neutral-400); font-size: var(--text-xs);">
              No supporting excerpt available in the current record.
            </div>
          `}
          <div style="display: flex; align-items: center; gap: var(--space-4); margin-top: var(--space-3); flex-wrap: wrap;">
            ${source.sourceUrl ? `
              <div class="source-link">
                <a href="${this.escapeAttr(source.sourceUrl)}" target="_blank" rel="noopener noreferrer">
                  View source record ${Icons.externalLink}
                </a>
              </div>
            ` : ''}
            ${source.recordId ? `
              <div style="font-size: var(--text-xxs); color: var(--text-tertiary);">
                Record ID: ${this.escape(source.recordId)}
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
          <div style="font-weight: var(--weight-semibold); color: var(--text-primary); margin-bottom: var(--space-1);">
            ${this.escape(finding.category)}
          </div>
          <div>${this.escape(finding.description)}</div>
          ${finding.sourceAttribution ? `
            <div style="margin-top: var(--space-2); font-size: var(--text-xxs); color: var(--text-tertiary);">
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
            ${quantity.conflictingSources.map(s => `<div>• ${this.escape(s)}</div>`).join('')}
          </div>
        ` : ''}
      `;
    }
    return `<div class="quantity-indicator quantity-available">${Icons.check} ${this.escape(quantity.value)}</div>`;
  },

  // ── Missing Fields ──
  _getMissingFields(record) {
    const missing = [];
    if (!record.botanicalName) missing.push('Botanical name');
    if (!record.plantPart) missing.push('Plant part');
    if (!record.preparationMethod) missing.push('Preparation method');
    if (!record.quantity || !record.quantity.value) missing.push('Documented quantity');
    if (record.missingFields) {
      if (record.missingFields.detailedSafetyProfile) missing.push('Detailed safety profile');
    }
    return missing;
  },

  // ── Accordion ──
  accordion(id, title, content, defaultOpen = false) {
    return `
      <div class="accordion" id="accordion-${id}">
        <button class="accordion-trigger" aria-expanded="${defaultOpen}" aria-controls="accordion-content-${id}" id="accordion-btn-${id}">
          <span>${title}</span>
          <span class="accordion-icon">${Icons.chevronDown}</span>
        </button>
        <div class="accordion-content ${defaultOpen ? 'open' : ''}" id="accordion-content-${id}" role="region" aria-labelledby="accordion-btn-${id}">
          ${content}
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
            ${this.escape(title)}
            ${statusBadge}
          </div>
          <div class="pipeline-desc">${description}</div>
        </div>
      </div>
    `;
  },

  // ── Status Badge ──
  statusBadge(status) {
    const labels = { planned: 'Planned', 'in-dev': 'In Development', available: 'Available' };
    const classes = { planned: 'status-planned', 'in-dev': 'status-in-dev', available: 'status-available' };
    return `<span class="status-badge ${classes[status] || 'status-planned'}">${labels[status] || status}</span>`;
  },

  // ── Metric Card ──
  metricCard(label, value, hasData) {
    return `
      <div class="metric-card">
        <div class="metric-label">${this.escape(label)}</div>
        ${hasData && value !== null
          ? `<div class="metric-value">${value}</div>`
          : `<div class="metric-pending">Awaiting evaluation</div>`
        }
      </div>
    `;
  },

  // ── Normalized Symptom Chip ──
  symptomLabel(symptom) {
    return `
      <span class="chip chip-symptom" title="${symptom.standardizedTerm ? this.escapeAttr(symptom.standardizedTerm) : ''}">
        ${this.escape(symptom.label)}
        ${symptom.standardizedTerm ? `<span style="font-size: var(--text-xxs); color: var(--color-primary-700); margin-left: var(--space-1); font-weight: var(--weight-regular);">(${this.escape(symptom.standardizedTerm)})</span>` : ''}
      </span>
    `;
  },

  // ── Process Step (How It Works) ──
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
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  },

  escapeAttr(str) {
    if (!str) return '';
    return str.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/'/g, '&#39;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  },
};
