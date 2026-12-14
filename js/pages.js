/* ============================================================
   PAGES — Purpose-driven page rendering & full interactivity
   1. Home: Symptom Analyzer Workbench (#/)
   2. Results: Triage, Differential Diagnosis & Remedies (#/results)
   3. Explore: Searchable 61-Monograph Catalog & Drawer (#/explore)
   4. Methodology: Live Benchmarks, Health & Retrieval Lab (#/methodology)
   5. About: Clinical Scope & Expandable Architecture FAQ (#/about)
   ============================================================ */

const Pages = {
  _recentKey: 'ayurvidya_recent_queries',

  _getRecentQueries() {
    try {
      const raw = sessionStorage.getItem(this._recentKey);
      return raw ? JSON.parse(raw) : [];
    } catch {
      return [];
    }
  },

  _saveRecentQuery(query, primaryDiagnosisName) {
    try {
      const existing = this._getRecentQueries().filter(item => item.query.toLowerCase() !== query.toLowerCase());
      existing.unshift({ query, primary: primaryDiagnosisName || 'Retrieved records', ts: Date.now() });
      sessionStorage.setItem(this._recentKey, JSON.stringify(existing.slice(0, 4)));
    } catch {
      // Ignore storage quota issues
    }
  },

  // ══════════════════════════════════════════════════
  // 1. HOME — SYMPTOM ANALYZER WORKBENCH
  // ══════════════════════════════════════════════════
  async renderHome(container) {
    const chips = await AyurService.getSymptomSuggestions();
    const initialText = window._refineQueryText || '';
    window._refineQueryText = '';
    const recent = this._getRecentQueries();

    container.innerHTML = `
      <section class="page-header-band">
        <div class="container">
          <span class="page-eyebrow">${Icons.stethoscope} 115-Disease Differential &amp; Monograph Retrieval</span>
          <h1>Symptom Analyzer Workbench</h1>
          <p>Describe symptoms in natural language to surface weighted differential considerations, physician warning signs, and source-grounded traditional Ayurvedic remedies.</p>
        </div>
      </section>

      <section class="analyzer-workspace view-enter" aria-label="Symptom analyzer workspace">
        <div class="container">
          <div class="analyzer-grid">
            <div>
              ${Components.symptomPanel({ showChips: true, chipsList: chips, initialText, showPresets: true })}

              ${recent.length > 0 ? `
                <div class="recent-queries-box" id="recent-queries-box">
                  <div class="recent-queries-header">
                    <span class="recent-queries-title">${Icons.clock} Recent Assessments</span>
                    <button type="button" class="btn-ghost btn-sm" id="clear-recent-btn" style="font-size:var(--text-xs);">Clear</button>
                  </div>
                  <div class="recent-query-list">
                    ${recent.map(r => `
                      <button type="button" class="recent-query-item js-rerun-query" data-query="${Components.escapeAttr(r.query)}">
                        <span class="recent-query-text">${Components.escape(r.query)}</span>
                        <span class="recent-query-diag">${Components.escape(r.primary)}</span>
                      </button>
                    `).join('')}
                  </div>
                </div>
              ` : ''}
            </div>

            <aside aria-label="System overview and workflow">
              <div class="rail-card">
                <h3 style="font-size: var(--text-h3); margin-bottom: var(--space-2);">Coverage &amp; Grounding</h3>
                <p style="font-size: var(--text-xs); color: var(--text-secondary); margin-bottom: var(--space-3);">
                  Every symptom analysis combines probabilistic multi-symptom scoring with verified classical pharmacopoeias.
                </p>
                <div class="rail-stats-row">
                  <div class="rail-stat-box">
                    <div class="rail-stat-num">115</div>
                    <div class="rail-stat-label">Clinical conditions</div>
                  </div>
                  <div class="rail-stat-box">
                    <div class="rail-stat-num">61</div>
                    <div class="rail-stat-label">Curated monographs</div>
                  </div>
                </div>
                <div style="display:flex; gap:var(--space-2); flex-wrap:wrap; margin-top:var(--space-3);">
                  <a href="#/explore" class="btn btn-secondary btn-sm">${Icons.bookOpen} Browse Catalog</a>
                  <a href="#/methodology" class="btn btn-secondary btn-sm">${Icons.barChart} Live Benchmarks</a>
                </div>
              </div>

              <div class="rail-card">
                <h3 style="font-size: var(--text-h3); margin-bottom: var(--space-2);">How Analysis Works</h3>
                <div class="process-timeline">
                  ${Components.processStep(1, 'Normalize & Check Red Flags', 'Maps colloquial English/Hindi phrases, handles negations ("no fever"), and flags emergencies first.')}
                  ${Components.processStep(2, 'Differential Scoring', 'Ranks top candidate conditions across 115 diseases with diagnostic tests and doctor questions.')}
                  ${Components.processStep(3, 'Source-Grounded Remedies', 'Retrieves CCRAS & IMPPAT monographs via hybrid BM25 + FAISS search with dosage & safety notes.')}
                </div>
              </div>

              ${Components.prototypeNotice()}
            </aside>
          </div>
        </div>
      </section>
    `;

    this._bindSymptomForm(container);
  },

  // ══════════════════════════════════════════════════
  // 2. RESULTS VIEW — TRIAGE, DIFFERENTIAL & REMEDIES
  // ══════════════════════════════════════════════════
  renderResults(container, response) {
    if (!response) {
      window.location.hash = '#/';
      return;
    }

    const breadcrumbHtml = Components.breadcrumbs([
      { label: 'Symptom Analyzer', href: '#/' },
      { label: 'Analysis Results' },
    ]);

    if (response.status === 'error') {
      container.innerHTML = `
        ${breadcrumbHtml}
        <div class="container view-enter" style="padding: var(--space-8) 0;">
          ${Components.errorState(response.errorMessage || 'An unexpected error occurred.')}
        </div>
      `;
      this._bindResultsInteractions(container, response);
      return;
    }

    if (response.status === 'no_results' || (response.records.length === 0 && !response.safetyAlert)) {
      container.innerHTML = `
        ${breadcrumbHtml}
        <div class="container view-enter" style="padding: var(--space-8) 0;">
          ${Components.emptyState({
            title: 'No matching records found',
            description: 'We could not find documented records matching your description. Try rephrasing your symptoms or adding duration/severity details.'
          })}
        </div>
      `;
      this._bindResultsInteractions(container, response);
      return;
    }

    const symptomsHtml = response.normalizedSymptoms.length > 0
      ? `<div class="results-symptoms">${response.normalizedSymptoms.map(s => Components.symptomLabel(s)).join('')}</div>`
      : '';

    const allSafetyFindings = response.records.flatMap(r => r.safetyFindings || []);
    const highSeverity = allSafetyFindings.filter(f => f.severity === 'high');

    container.innerHTML = `
      ${breadcrumbHtml}
      <section class="results-header view-enter">
        <div class="container">
          ${response.isDemoData ? Components.demoBanner() : ''}
          <div class="results-summary" style="margin-top: ${response.isDemoData ? 'var(--space-4)' : '0'};">
            <div class="results-query-section">
              <div class="results-query-label">Entered Symptom Description</div>
              <p class="results-query-text">"${Components.escape(response.originalText)}"</p>
              ${symptomsHtml}
            </div>
            <div class="results-actions">
              <button type="button" class="btn btn-secondary btn-sm" id="refine-query-btn">
                ${Icons.edit} <span>Refine query</span>
              </button>
              <button type="button" class="btn btn-secondary btn-sm" id="copy-summary-btn">
                ${Icons.copy} <span>Copy summary</span>
              </button>
              <button type="button" class="btn btn-secondary btn-sm" id="print-report-btn">
                ${Icons.printer} <span>Print</span>
              </button>
            </div>
          </div>
          <div class="results-meta">
            <div class="results-meta-item">
              ${Icons.book}
              <span><strong>${response.totalResults}</strong> remedy record${response.totalResults !== 1 ? 's' : ''} retrieved</span>
            </div>
            ${response.differentialDiagnoses && response.differentialDiagnoses.length > 0 ? `
              <div class="results-meta-item">
                ${Icons.stethoscope}
                <span><strong>${response.differentialDiagnoses.length}</strong> differential considerations ranked</span>
              </div>
            ` : ''}
            ${response.retrievalMethod ? `
              <div class="results-meta-item">
                <span>Method: <strong>${Components.escape(response.retrievalMethod)}</strong></span>
              </div>
            ` : ''}
            ${response.isDemoData ? `<span class="demo-indicator">Demo data</span>` : ''}
          </div>
        </div>
      </section>

      <section class="results-body view-enter" aria-label="Analysis results">
        <div class="container">
          <button type="button" class="btn btn-secondary btn-sm mobile-safety-toggle" id="mobile-safety-toggle" aria-expanded="false" aria-controls="results-sidebar">
            <span style="display:inline-flex; align-items:center; gap:6px;">${Icons.shieldAlert} Emergency Red-Flag &amp; Safety Panel</span>
            <span>${Icons.chevronDown}</span>
          </button>

          <div class="results-layout">
            <div class="results-main">
              ${response.safetyAlert ? `
                <div class="notice notice-danger" role="alert" style="margin-bottom: var(--space-6);">
                  <div class="notice-icon">${Icons.shieldAlert}</div>
                  <div class="notice-content">
                    <span class="notice-title">Emergency Safety Alert</span>
                    ${Components.escape(response.safetyAlert)}
                  </div>
                </div>
              ` : ''}

              ${response.syndromeAlert ? Components.syndromeAlertBanner(response.syndromeAlert) : ''}

              ${response.differentialDiagnoses && response.differentialDiagnoses.length > 0
                ? Components.differentialDiagnosisSection(
                    response.differentialDiagnoses,
                    response.primaryDiagnosis,
                    response.followUpQuestions,
                    response.clinicalSummary
                  )
                : ''}

              ${response.records.length > 0 ? `
                <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: var(--space-3); margin-bottom: var(--space-3);">
                  <h2 style="font-size: var(--text-h2); margin: 0;">
                    ${response.syndromeAlert ? 'Documented Supportive Remedies (Under Medical Direction)' : 'Documented Traditional Remedies'}
                  </h2>
                  <span id="visible-remedies-count" style="font-size: var(--text-xs); color: var(--text-secondary);">
                    Showing ${response.records.length} of ${response.records.length}
                  </span>
                </div>

                ${Components.filterToolbar(response.records)}

                <div id="results-records-list">
                  ${response.records.map((record, i) => Components.resultRecord(record, i)).join('')}
                </div>
              ` : ''}
            </div>

            <aside class="results-sidebar mobile-collapsed" id="results-sidebar" aria-label="Safety and evidence summary">
              ${Components.redFlagScreener()}

              <div class="safety-panel">
                <div class="safety-header">
                  ${Icons.shield}
                  <span>Safety &amp; Clinical Guidance</span>
                </div>
                <div class="safety-body">
                  ${highSeverity.length > 0 ? `
                    <div class="notice notice-danger" style="margin-bottom: var(--space-3);">
                      <div class="notice-icon">${Icons.alertCircle}</div>
                      <div class="notice-content">
                        <span class="notice-title">${highSeverity.length} high-priority safety note${highSeverity.length !== 1 ? 's' : ''}</span>
                        Review each card's safety notes carefully before considering traditional preparations.
                      </div>
                    </div>
                  ` : ''}
                  ${Components.prototypeNotice()}
                  <div style="margin-top: var(--space-3); padding-top: var(--space-3); border-top: 1px solid var(--border-light); font-size: var(--text-xs); color: var(--text-secondary);">
                    In case of severe chest pain, difficulty breathing, or acute deterioration, seek emergency medical care immediately.
                  </div>
                </div>
              </div>

              <div class="card">
                <h3 class="card-title" style="font-size: var(--text-base); margin-bottom: var(--space-2);">Evidence Grounding</h3>
                <p style="font-size: var(--text-xs); color: var(--text-secondary); margin-bottom: var(--space-2);">
                  All monographs cite primary sources from IMPPAT 2.0, CCRAS, and the AYUSH Research Portal.
                </p>
                <p style="font-size: var(--text-xs); color: var(--text-tertiary); margin:0;">
                  Expand "View source record" on any remedy card to inspect original excerpts and copy formatted citations.
                </p>
              </div>
            </aside>
          </div>
        </div>
      </section>
    `;

    this._bindResultsInteractions(container, response);
  },

  // ══════════════════════════════════════════════════
  // 3. EXPLORE — SEARCHABLE 61-MONOGRAPH CATALOG
  // ══════════════════════════════════════════════════
  async renderExplore(container) {
    const state = {
      page: 1,
      pageSize: 12,
      sortBy: '',
      filter: 'all',
      viewMode: 'grid', // 'grid' | 'table'
      searchQuery: '',
      searchMethod: 'hybrid',
      records: [],
      total: 0,
      totalPages: 1,
    };

    container.innerHTML = `
      ${Components.breadcrumbs([
        { label: 'Symptom Analyzer', href: '#/' },
        { label: 'Remedy Catalog' },
      ])}
      <section class="page-header-band">
        <div class="container">
          <span class="page-eyebrow">${Icons.book} Curated Pharmacopoeia Index</span>
          <h1>Ayurvedic Remedy &amp; Monograph Catalog</h1>
          <p>Browse all 61 documented single-herb and classical polyherbal monographs, or test keyword, dense semantic, and hybrid RRF search directly.</p>
        </div>
      </section>

      <section class="catalog-body view-enter" aria-label="Remedy catalog explorer">
        <div class="container">
          <div class="catalog-controls">
            <form id="catalog-search-form" class="catalog-search-row">
              <div class="catalog-search-input-wrap">
                <label for="catalog-search-input" class="visually-hidden">Search herbs, Sanskrit names, or indications</label>
                <input
                  type="search"
                  id="catalog-search-input"
                  class="form-input"
                  placeholder="Search herbs, botanical names, Sanskrit terms, or indications (e.g. Tulsi, Kasa, liver)…"
                />
              </div>
              <select id="catalog-method-select" class="form-select" aria-label="Search method">
                <option value="hybrid">Hybrid (BM25 + FAISS)</option>
                <option value="semantic">Semantic (FAISS Vectors)</option>
                <option value="keyword">Keyword (BM25 Exact)</option>
              </select>
              <button type="submit" class="btn btn-primary">
                ${Icons.search} <span>Search</span>
              </button>
              <button type="button" class="btn btn-secondary" id="catalog-reset-btn" style="display:none;">
                Reset
              </button>
            </form>

            <div class="catalog-filter-row">
              <div class="filter-group">
                <span class="filter-label">${Icons.filter} Filter:</span>
                <button type="button" class="filter-btn active" data-cat-filter="all">All</button>
                <button type="button" class="filter-btn" data-cat-filter="dosage">Documented Dosage</button>
                <button type="button" class="filter-btn" data-cat-filter="safety">With Safety Alerts</button>
              </div>
              <div class="filter-group">
                <label for="catalog-sort-select" class="filter-label" style="margin-bottom:0;">Sort:</label>
                <select id="catalog-sort-select" class="form-select">
                  <option value="">Default Order</option>
                  <option value="commonName">Name (A–Z)</option>
                </select>
                <div class="view-toggle-group" role="group" aria-label="View layout">
                  <button type="button" class="view-toggle-btn active" data-view="grid" aria-pressed="true">${Icons.grid} Grid</button>
                  <button type="button" class="view-toggle-btn" data-view="table" aria-pressed="false">${Icons.list} Table</button>
                </div>
              </div>
            </div>
          </div>

          <div id="catalog-status-bar" style="display:flex; justify-content:space-between; align-items:center; margin-bottom:var(--space-4); font-size:var(--text-xs); color:var(--text-secondary);"></div>
          <div id="catalog-results-container">
            <div class="catalog-grid">
              ${[1, 2, 3, 4, 5, 6].map(() => `<div class="skeleton" style="height:210px;"></div>`).join('')}
            </div>
          </div>
          <div id="catalog-pagination-bar"></div>
        </div>
      </section>
    `;

    const resultsEl = container.querySelector('#catalog-results-container');
    const statusBar = container.querySelector('#catalog-status-bar');
    const paginationBar = container.querySelector('#catalog-pagination-bar');
    const searchForm = container.querySelector('#catalog-search-form');
    const searchInput = container.querySelector('#catalog-search-input');
    const methodSelect = container.querySelector('#catalog-method-select');
    const resetBtn = container.querySelector('#catalog-reset-btn');
    const sortSelect = container.querySelector('#catalog-sort-select');
    const filterBtns = container.querySelectorAll('[data-cat-filter]');
    const viewBtns = container.querySelectorAll('[data-view]');

    const renderList = () => {
      let filtered = [...state.records];
      if (state.filter === 'dosage') {
        filtered = filtered.filter(r => r.quantity && r.quantity.value);
      } else if (state.filter === 'safety') {
        filtered = filtered.filter(r => r.safetyFindings && r.safetyFindings.length > 0);
      }

      if (state.searchQuery && state.sortBy === 'commonName') {
        filtered.sort((a, b) => (a.commonName || '').localeCompare(b.commonName || ''));
      }

      statusBar.innerHTML = state.searchQuery
        ? `<span>Search results for <strong>"${Components.escape(state.searchQuery)}"</strong> using <strong>${Components.escape(state.searchMethod)}</strong> (${filtered.length} shown)</span>`
        : `<span>Showing <strong>${filtered.length}</strong> of <strong>${state.total}</strong> documented monographs (Page ${state.page} of ${state.totalPages})</span>`;

      if (filtered.length === 0) {
        resultsEl.innerHTML = Components.emptyState({
          title: 'No monographs match this filter',
          description: 'Try clearing the active filter or searching with broader botanical or symptom terms.',
        });
        const backBtn = resultsEl.querySelector('#empty-back-btn');
        if (backBtn) {
          backBtn.textContent = 'Reset filters';
          backBtn.addEventListener('click', () => {
            state.filter = 'all';
            filterBtns.forEach(b => b.classList.toggle('active', b.dataset.catFilter === 'all'));
            renderList();
          });
        }
        paginationBar.innerHTML = '';
        return;
      }

      if (state.viewMode === 'table') {
        resultsEl.innerHTML = `
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Common Name</th>
                  <th>Botanical &amp; Sanskrit</th>
                  <th>Part</th>
                  <th>Dosage</th>
                  <th>Safety</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                ${filtered.map(r => {
                  const hasQty = !!(r.quantity && r.quantity.value);
                  const safetyCount = (r.safetyFindings || []).length;
                  return `
                    <tr>
                      <td><strong>${Components.escape(r.commonName)}</strong></td>
                      <td>
                        <div style="font-style:italic; color:var(--color-green-700);">${Components.escape(r.botanicalName || '—')}</div>
                        <div style="font-size:var(--text-xs); color:var(--text-secondary);">${Components.escape(r.sanskritName || '')}</div>
                      </td>
                      <td>${Components.escape(r.plantPart || '—')}</td>
                      <td>${hasQty ? `<span class="badge badge-primary">${Components.escape(r.quantity.value)}</span>` : `<span class="data-missing">Not listed</span>`}</td>
                      <td>${safetyCount > 0 ? `<span class="badge badge-accent">${safetyCount} note${safetyCount !== 1 ? 's' : ''}</span>` : `<span class="badge badge-neutral">None</span>`}</td>
                      <td>
                        <button type="button" class="btn btn-secondary btn-sm js-open-monograph" data-record-id="${Components.escapeAttr(r.id)}">
                          Inspect
                        </button>
                      </td>
                    </tr>
                  `;
                }).join('')}
              </tbody>
            </table>
          </div>
        `;
      } else {
        resultsEl.innerHTML = `<div class="catalog-grid">${filtered.map(r => Components.catalogCard(r)).join('')}</div>`;
      }

      // Bind monograph drawer openers
      resultsEl.querySelectorAll('.js-open-monograph').forEach(btn => {
        btn.addEventListener('click', () => this._openMonographDrawer(btn.dataset.recordId));
      });

      // Pagination only in catalog browse mode
      if (!state.searchQuery && state.totalPages > 1) {
        paginationBar.innerHTML = `
          <div class="pagination-bar">
            <span class="pagination-info">Page ${state.page} of ${state.totalPages} (${state.total} total monographs)</span>
            <div class="pagination-actions">
              <button type="button" class="btn btn-secondary btn-sm" id="cat-prev-btn" ${state.page <= 1 ? 'disabled' : ''}>
                ${Icons.arrowLeft} Previous
              </button>
              <button type="button" class="btn btn-secondary btn-sm" id="cat-next-btn" ${state.page >= state.totalPages ? 'disabled' : ''}>
                Next ${Icons.arrowRight}
              </button>
            </div>
          </div>
        `;
        const prevBtn = paginationBar.querySelector('#cat-prev-btn');
        const nextBtn = paginationBar.querySelector('#cat-next-btn');
        if (prevBtn) prevBtn.addEventListener('click', () => { state.page -= 1; loadCatalog(); });
        if (nextBtn) nextBtn.addEventListener('click', () => { state.page += 1; loadCatalog(); });
      } else {
        paginationBar.innerHTML = '';
      }
    };

    const loadCatalog = async () => {
      resultsEl.innerHTML = `<div class="catalog-grid">${[1, 2, 3, 4, 5, 6].map(() => `<div class="skeleton" style="height:210px;"></div>`).join('')}</div>`;
      if (state.searchQuery) {
        const res = await AyurService.searchCatalog(state.searchQuery, state.searchMethod, 18);
        state.records = res.records;
        state.total = res.totalResults;
        state.totalPages = 1;
      } else {
        const res = await AyurService.listRecords({
          page: state.page,
          pageSize: state.pageSize,
          sortBy: state.sortBy || null,
        });
        state.records = res.records;
        state.total = res.total;
        state.totalPages = res.totalPages;
      }
      renderList();
    };

    searchForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const q = searchInput.value.trim();
      if (!q) {
        state.searchQuery = '';
        resetBtn.style.display = 'none';
        state.page = 1;
        loadCatalog();
        return;
      }
      state.searchQuery = q;
      state.searchMethod = methodSelect.value;
      resetBtn.style.display = 'inline-flex';
      loadCatalog();
    });

    resetBtn.addEventListener('click', () => {
      searchInput.value = '';
      state.searchQuery = '';
      state.page = 1;
      resetBtn.style.display = 'none';
      loadCatalog();
    });

    filterBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        state.filter = btn.dataset.catFilter;
        filterBtns.forEach(b => b.classList.toggle('active', b === btn));
        renderList();
      });
    });

    sortSelect.addEventListener('change', () => {
      state.sortBy = sortSelect.value;
      state.page = 1;
      if (state.searchQuery) {
        renderList();
      } else {
        loadCatalog();
      }
    });

    viewBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        state.viewMode = btn.dataset.view;
        viewBtns.forEach(b => {
          const active = b === btn;
          b.classList.toggle('active', active);
          b.setAttribute('aria-pressed', String(active));
        });
        renderList();
      });
    });

    loadCatalog();
  },

  async _openMonographDrawer(recordId) {
    const existing = document.getElementById('monograph-drawer-backdrop');
    if (existing) existing.remove();

    const backdrop = document.createElement('div');
    backdrop.id = 'monograph-drawer-backdrop';
    backdrop.className = 'drawer-backdrop';
    backdrop.setAttribute('role', 'dialog');
    backdrop.setAttribute('aria-modal', 'true');
    backdrop.setAttribute('aria-label', 'Monograph details');
    backdrop.innerHTML = `
      <div class="drawer-panel">
        <div class="drawer-header">
          <div>
            <div class="data-label">Curated Monograph</div>
            <h2 style="margin:0;">Loading monograph…</h2>
          </div>
          <button type="button" class="btn btn-secondary btn-sm" id="drawer-close-btn" aria-label="Close monograph drawer">
            ${Icons.x} Close
          </button>
        </div>
        <div class="drawer-body" id="drawer-body">
          <div class="skeleton skeleton-title"></div>
          <div class="skeleton skeleton-line"></div>
          <div class="skeleton skeleton-line skeleton-line-medium"></div>
          <div class="skeleton skeleton-block"></div>
        </div>
      </div>
    `;
    document.body.appendChild(backdrop);

    const closeDrawer = () => {
      backdrop.remove();
      document.removeEventListener('keydown', onEsc);
    };
    const onEsc = (e) => { if (e.key === 'Escape') closeDrawer(); };
    document.addEventListener('keydown', onEsc);
    backdrop.addEventListener('click', (e) => { if (e.target === backdrop) closeDrawer(); });
    backdrop.querySelector('#drawer-close-btn').addEventListener('click', closeDrawer);

    const record = await AyurService.getRecordById(recordId);
    const bodyEl = backdrop.querySelector('#drawer-body');
    const titleEl = backdrop.querySelector('.drawer-header h2');

    if (!record) {
      titleEl.textContent = 'Monograph not found';
      bodyEl.innerHTML = Components.errorState('Could not load details for this record.', { showRetry: false });
      return;
    }

    titleEl.textContent = record.commonName;
    bodyEl.innerHTML = `
      <div style="margin-bottom: var(--space-5);">
        ${record.botanicalName ? `<p class="result-record-botanical" style="font-size:var(--text-base); margin-bottom:2px;">${Components.escape(record.botanicalName)}</p>` : ''}
        ${record.sanskritName ? `<p class="result-record-sanskrit" style="margin:0;">Sanskrit: ${Components.escape(record.sanskritName)}</p>` : ''}
      </div>

      <div class="result-record-grid" style="background:var(--bg-surface-subtle); padding:var(--space-4); border-radius:var(--radius-md); border:1px solid var(--border-light); margin-bottom:var(--space-5);">
        <div>
          <div class="data-label">Plant Part</div>
          <div class="data-value">${Components.escape(record.plantPart || 'Not specified')}</div>
        </div>
        <div>
          <div class="data-label">Documented Quantity</div>
          ${Components._renderQuantity(record.quantity)}
        </div>
      </div>

      <div style="margin-bottom:var(--space-5);">
        <div class="data-label">Preparation Method</div>
        <p style="font-size:var(--text-sm); margin-top:4px;">${Components.escape(record.preparationMethod || 'Not documented in available sources.')}</p>
      </div>

      <div style="margin-bottom:var(--space-5);">
        <div class="data-label">Traditional Uses &amp; Classical Indications</div>
        <p style="font-size:var(--text-sm); margin-top:4px;">${Components.escape(record.traditionalUse || 'Not documented.')}</p>
      </div>

      <div style="margin-bottom:var(--space-5);">
        <h3 style="font-size:var(--text-base); margin-bottom:var(--space-2);">Primary Sources (${(record.sources || []).length})</h3>
        <div style="background:var(--bg-surface-subtle); padding:var(--space-3) var(--space-4); border-radius:var(--radius-md); border:1px solid var(--border-light);">
          ${(record.sources || []).map(s => Components.sourceCitation(s)).join('') || '<span class="data-missing">No citations recorded.</span>'}
        </div>
      </div>

      <div>
        <h3 style="font-size:var(--text-base); margin-bottom:var(--space-2);">Safety &amp; Contraindications (${(record.safetyFindings || []).length})</h3>
        <div style="background:var(--bg-surface-subtle); padding:var(--space-3) var(--space-4); border-radius:var(--radius-md); border:1px solid var(--border-light);">
          ${(record.safetyFindings || []).map(f => Components.safetyItem(f)).join('') || '<span class="data-missing">No specific safety warnings listed.</span>'}
        </div>
      </div>
    `;

    // Bind copy buttons inside drawer
    bodyEl.querySelectorAll('.js-copy-citation').forEach(btn => {
      btn.addEventListener('click', () => this._copyText(btn.dataset.citation, btn, 'Citation copied to clipboard'));
    });

    const footer = document.createElement('div');
    footer.className = 'drawer-footer';
    footer.innerHTML = `
      <span style="font-size:var(--text-xs); color:var(--text-secondary);">Record ID: <code>${Components.escape(record.id)}</code></span>
      <button type="button" class="btn btn-primary btn-sm" id="drawer-analyze-btn">
        ${Icons.search} <span>Analyze related symptoms</span>
      </button>
    `;
    backdrop.querySelector('.drawer-panel').appendChild(footer);
    footer.querySelector('#drawer-analyze-btn').addEventListener('click', () => {
      window._refineQueryText = `Symptoms traditionally supported by ${record.commonName}`;
      closeDrawer();
      window.location.hash = '#/';
    });
  },

  // ══════════════════════════════════════════════════
  // 4. METHODOLOGY — LIVE BENCHMARKS & RETRIEVAL LAB
  // ══════════════════════════════════════════════════
  async renderMethodology(container) {
    container.innerHTML = `
      ${Components.breadcrumbs([
        { label: 'Symptom Analyzer', href: '#/' },
        { label: 'Methodology & Benchmarks' },
      ])}
      <section class="page-header-band">
        <div class="container">
          <span class="page-eyebrow">${Icons.barChart} Live Evaluation &amp; Retrieval Architecture</span>
          <h1>Sources, Benchmarks &amp; Retrieval Methodology</h1>
          <p>Inspect live backend evaluation metrics, system health diagnostics, and run side-by-side Keyword vs. Semantic vs. Hybrid retrieval experiments.</p>
        </div>
      </section>

      <section class="methodology-body view-enter">
        <div class="container">
          <!-- Live Evaluation Metrics -->
          <div class="methodology-section">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:var(--space-3); margin-bottom:var(--space-4);">
              <h2 style="margin:0; border:none; padding:0;">Retrieval &amp; Grounding Benchmarks</h2>
              <button type="button" class="btn btn-secondary btn-sm" id="refresh-metrics-btn">
                ${Icons.refresh} <span>Refresh live metrics</span>
              </button>
            </div>
            <div id="live-metrics-wrap">
              <div class="research-metrics-grid">
                ${[1, 2, 3, 4, 5, 6].map(() => `<div class="skeleton" style="height:105px;"></div>`).join('')}
              </div>
            </div>
            <div id="live-health-wrap" style="margin-top: var(--space-5);"></div>
          </div>

          <!-- Interactive Retrieval Comparison Lab -->
          <div class="methodology-section">
            <h2>Interactive Retrieval Comparison Lab</h2>
            <div class="comparison-tabs" role="tablist" aria-label="Retrieval strategy explanation">
              <button type="button" class="comparison-tab-btn active" role="tab" aria-selected="true" data-tab="hybrid">Hybrid (BM25 + FAISS RRF)</button>
              <button type="button" class="comparison-tab-btn" role="tab" aria-selected="false" data-tab="semantic">Dense Semantic (FAISS)</button>
              <button type="button" class="comparison-tab-btn" role="tab" aria-selected="false" data-tab="keyword">Lexical Baseline (BM25)</button>
            </div>
            <div class="comparison-tab-content active" data-tab-panel="hybrid">
              <p style="margin-bottom:0;"><strong>Reciprocal Rank Fusion (RRF, k=60)</strong> merges lexical BM25 scores and 384-dimensional FAISS cosine rankings so exact herb/Sanskrit terms and natural colloquial symptom phrases reinforce one another.</p>
            </div>
            <div class="comparison-tab-content" data-tab-panel="semantic">
              <p style="margin-bottom:0;"><strong>FAISS IndexFlatIP + MiniLM-L6-v2</strong> maps symptom descriptions to dense normalized vectors across 61 curated monographs, capturing conceptual similarity even without exact keyword overlap.</p>
            </div>
            <div class="comparison-tab-content" data-tab-panel="keyword">
              <p style="margin-bottom:0;"><strong>Okapi BM25</strong> scores term frequency and inverse document frequency across monograph titles, botanical names, and traditional indications as an interpretable lexical baseline.</p>
            </div>

            <div class="lab-panel">
              <h3 style="font-size:var(--text-base); margin-bottom:var(--space-2);">Compare Live Rankings Side-by-Side</h3>
              <form id="lab-compare-form" style="display:flex; gap:var(--space-3); flex-wrap:wrap;">
                <label for="lab-query-input" class="visually-hidden">Comparison query</label>
                <input type="text" id="lab-query-input" class="form-input" style="flex:1; min-width:220px;" value="dry cough and throat irritation" placeholder="Enter a symptom or herb query…" />
                <button type="submit" class="btn btn-primary" id="lab-run-btn">${Icons.activity} <span>Run 3-Way Comparison</span></button>
              </form>
              <div id="lab-results-wrap" style="margin-top:var(--space-4);"></div>
            </div>
          </div>

          <!-- Active Pipeline Stages -->
          <div class="methodology-section">
            <h2>Active Pipeline Stages</h2>
            <div id="pipeline-stages-wrap"></div>
          </div>

          <!-- Primary Knowledge Sources -->
          <div class="methodology-section">
            <h2>Primary Knowledge Sources</h2>
            <div class="two-col-wide-narrow">
              <ul class="sources-list">
                <li class="source-item">
                  <div class="source-icon-wrapper">${Icons.database}</div>
                  <div class="source-info">
                    <h3>IMPPAT 2.0</h3>
                    <p>Indian Medicinal Plants, Phytochemistry and Therapeutics (IMSc Chennai) — botanical names, parts used, and documented uses.</p>
                    <a href="https://cb.imsc.res.in/imppat/" target="_blank" rel="noopener noreferrer">Visit IMPPAT Database ${Icons.externalLink}</a>
                  </div>
                </li>
                <li class="source-item">
                  <div class="source-icon-wrapper">${Icons.book}</div>
                  <div class="source-info">
                    <h3>CCRAS Research Monograph Series</h3>
                    <p>Central Council for Research in Ayurvedic Sciences (Ministry of AYUSH) — classical formulations and clinical monographs.</p>
                    <a href="https://ccras.nic.in/" target="_blank" rel="noopener noreferrer">Visit CCRAS ${Icons.externalLink}</a>
                  </div>
                </li>
                <li class="source-item">
                  <div class="source-icon-wrapper">${Icons.bookOpen}</div>
                  <div class="source-info">
                    <h3>AYUSH Research Portal</h3>
                    <p>Ministry of AYUSH repository cataloging clinical studies, pharmacopoeia references, and safety advisories.</p>
                    <a href="https://ayushportal.nic.in/" target="_blank" rel="noopener noreferrer">Visit AYUSH Research Portal ${Icons.externalLink}</a>
                  </div>
                </li>
              </ul>
              <div class="notice" style="margin-bottom:0;">
                <div class="notice-icon">${Icons.info}</div>
                <div class="notice-content">
                  <span class="notice-title">Strict Provenance Rules</span>
                  Missing or conflicting dosages across classical sources are flagged explicitly rather than averaged or fabricated.
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    `;

    // Tab switching
    const tabBtns = container.querySelectorAll('.comparison-tab-btn');
    const tabPanels = container.querySelectorAll('.comparison-tab-content');
    tabBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        const key = btn.dataset.tab;
        tabBtns.forEach(b => {
          const active = b === btn;
          b.classList.toggle('active', active);
          b.setAttribute('aria-selected', String(active));
        });
        tabPanels.forEach(p => p.classList.toggle('active', p.dataset.tabPanel === key));
      });
    });

    const loadMetricsAndHealth = async () => {
      const metricsWrap = container.querySelector('#live-metrics-wrap');
      const healthWrap = container.querySelector('#live-health-wrap');
      const pipelineWrap = container.querySelector('#pipeline-stages-wrap');

      const [metrics, health, pipeline] = await Promise.all([
        AyurService.getMetrics(),
        AyurService.getHealthStatus(),
        AyurService.getPipelineInfo(),
      ]);

      if (metrics && metrics.hasData) {
        const fmtPct = (v) => v !== null && v !== undefined ? `${(v * 100).toFixed(1)}%` : null;
        metricsWrap.innerHTML = `
          <div class="research-metrics-grid">
            ${Components.metricCard('Precision@5', fmtPct(metrics.precisionAtK), true, { pct: (metrics.precisionAtK || 0) * 100, subtitle: 'Hybrid RRF retrieval' })}
            ${Components.metricCard('Recall@5', fmtPct(metrics.recallAtK), true, { pct: (metrics.recallAtK || 0) * 100, subtitle: 'Expected botanicals found' })}
            ${Components.metricCard('Mean Reciprocal Rank', metrics.mrr !== null ? metrics.mrr.toFixed(3) : null, true, { pct: (metrics.mrr || 0) * 100, subtitle: 'First relevant rank' })}
            ${Components.metricCard('Source Attribution', fmtPct(metrics.sourceAttributionAccuracy), true, { pct: (metrics.sourceAttributionAccuracy || 0) * 100, subtitle: 'Grounded citations' })}
            ${Components.metricCard('Quantity Fidelity', fmtPct(metrics.quantityFidelity), true, { pct: (metrics.quantityFidelity || 0) * 100, subtitle: 'Source-matched dosage' })}
            ${Components.metricCard('Unsupported Claims', fmtPct(metrics.unsupportedClaimRate), true, { pct: Math.max(2, (metrics.unsupportedClaimRate || 0) * 100), isAccent: true, subtitle: 'Lower is better' })}
          </div>
          <p style="font-size:var(--text-xs); color:var(--text-tertiary); margin-top:var(--space-2);">
            Note: Benchmarks above evaluate botanical monograph retrieval on the 10-query evaluation set (evaluated ${metrics.evaluationDate ? new Date(metrics.evaluationDate).toLocaleDateString() : 'recently'}).
          </p>
        `;
      } else {
        metricsWrap.innerHTML = `
          <div class="notice">
            <div class="notice-icon">${Icons.info}</div>
            <div class="notice-content">Live metrics unavailable while backend is offline. Start FastAPI on port 8000 to view live benchmark scores.</div>
          </div>
        `;
      }

      if (health && health.components && Object.keys(health.components).length > 0) {
        healthWrap.innerHTML = `
          <h3 style="font-size:var(--text-base); margin-bottom:var(--space-2);">Live Backend Component Diagnostics (${Components.escape(health.status)})</h3>
          <div class="health-grid">
            ${Object.entries(health.components).map(([name, info]) => `
              <div class="health-tile">
                <div class="health-tile-top">
                  <span class="health-tile-name">${Components.escape(name.replace(/_/g, ' '))}</span>
                  <span class="status-badge ${info.status === 'ok' ? 'status-available' : 'status-in-dev'}">${Components.escape(info.status)}</span>
                </div>
                <div class="health-tile-detail">${Components.escape(info.detail || '')}</div>
              </div>
            `).join('')}
          </div>
        `;
      } else {
        healthWrap.innerHTML = '';
      }

      const defaultStages = [
        { order: 1, name: 'Symptom Normalization & Negation', description: 'Maps 350+ clinical & Hindi/Sanskrit terms, tolerates typos, and separates negated symptoms.' },
        { order: 2, name: 'Emergency Red-Flag Pre-Check', description: 'Deterministic keyword & symptom screening for urgent emergencies prior to herbal retrieval.' },
        { order: 3, name: '115-Disease Weighted Differential Engine', description: 'Scores characteristic (3.5), common (2.0), and synergy combinations across 115 conditions.' },
        { order: 4, name: 'Hybrid BM25 + FAISS RRF Retrieval', description: 'Combines lexical BM25 and 384-dim all-MiniLM-L6-v2 FAISS cosine similarity via RRF.' },
        { order: 5, name: 'Grounded Synthesis & Quantity Validation', description: 'Surfaces classical dosages, conflicting source checks, and contraindication alerts.' },
      ];
      const stageList = (pipeline && Array.isArray(pipeline.stages) && pipeline.stages.length > 0) ? pipeline.stages : defaultStages;
      pipelineWrap.innerHTML = stageList.map((s, idx) =>
        Components.pipelineStep(s.order || idx + 1, s.name, s.description, 'available')
      ).join('');
    };

    const runComparison = async () => {
      const q = container.querySelector('#lab-query-input').value.trim();
      const wrap = container.querySelector('#lab-results-wrap');
      if (!q) return;
      wrap.innerHTML = `<div class="lab-results-grid">${[1, 2, 3].map(() => `<div class="skeleton" style="height:170px;"></div>`).join('')}</div>`;
      const [kw, sem, hyb] = await Promise.all([
        AyurService.searchCatalog(q, 'keyword', 3),
        AyurService.searchCatalog(q, 'semantic', 3),
        AyurService.searchCatalog(q, 'hybrid', 3),
      ]);
      const cols = [
        { title: 'Keyword (BM25)', data: kw },
        { title: 'Semantic (FAISS)', data: sem },
        { title: 'Hybrid (RRF)', data: hyb },
      ];
      wrap.innerHTML = `
        <div class="lab-results-grid">
          ${cols.map(c => `
            <div class="lab-col">
              <div class="lab-col-title">
                <span>${c.title}</span>
                <span class="badge badge-neutral">${c.data.records.length} hits</span>
              </div>
              ${c.data.records.slice(0, 3).map((rec, i) => `
                <div class="lab-hit-item">
                  <strong>#${i + 1} ${Components.escape(rec.commonName)}</strong>
                  <div style="color:var(--text-secondary); font-style:italic;">${Components.escape(rec.botanicalName || '')}</div>
                  ${rec.relevanceScore !== null && rec.relevanceScore !== undefined ? `<div style="font-family:var(--font-mono); color:var(--color-green-700);">Score: ${(rec.relevanceScore * 100).toFixed(1)}%</div>` : ''}
                </div>
              `).join('') || '<div class="data-missing">No results returned.</div>'}
            </div>
          `).join('')}
        </div>
      `;
    };

    container.querySelector('#refresh-metrics-btn').addEventListener('click', async () => {
      await loadMetricsAndHealth();
      Pages.showToast('Metrics and diagnostics refreshed');
    });

    container.querySelector('#lab-compare-form').addEventListener('submit', (e) => {
      e.preventDefault();
      runComparison();
    });

    await loadMetricsAndHealth();
    runComparison();
  },

  // ══════════════════════════════════════════════════
  // 5. ABOUT — CLINICAL GOVERNANCE & ARCHITECTURE FAQ
  // ══════════════════════════════════════════════════
  renderAbout(container) {
    container.innerHTML = `
      ${Components.breadcrumbs([
        { label: 'Symptom Analyzer', href: '#/' },
        { label: 'About & Clinical Governance' },
      ])}
      <section class="page-header-band">
        <div class="container">
          <span class="page-eyebrow">${Icons.shield} Scope, Safety &amp; Transparency</span>
          <h1>About AyurVidya</h1>
          <p>An evidence-grounded clinical differential and Ayurvedic pharmacopoeia explorer built for transparent academic inquiry.</p>
        </div>
      </section>

      <section class="about-body view-enter">
        <div class="container">
          <div class="about-section" style="max-width: var(--max-width-reading);">
            <h2>Purpose &amp; Design Philosophy</h2>
            <p style="color: var(--text-secondary);">
              AyurVidya bridges colloquial symptom descriptions and structured traditional Ayurvedic knowledge bases. Rather than generating ungrounded wellness advice, every result explicitly tracks botanical identity, preparation method, documented dosages, conflicting references, and clinical red-flag triage.
            </p>
          </div>

          <div class="about-section">
            <h2>Project Scope &amp; Clinical Boundaries</h2>
            <div class="scope-grid">
              <div class="card scope-card-is">
                <h4>What AyurVidya Provides</h4>
                <ul style="font-size: var(--text-sm); color: var(--text-secondary); margin-bottom:0;">
                  <li>Weighted multi-symptom differential consideration across 115 Indian conditions</li>
                  <li>Hybrid BM25 + dense vector retrieval across 61 documented monographs</li>
                  <li>Explicit citation grounding (IMPPAT 2.0, CCRAS, AYUSH Portal)</li>
                  <li>Transparent disclosure of missing or conflicting preparation quantities</li>
                </ul>
              </div>
              <div class="card scope-card-not">
                <h4>Clinical Boundaries (What It Is Not)</h4>
                <ul style="font-size: var(--text-sm); color: var(--text-secondary); margin-bottom:0;">
                  <li>Not a medical diagnostic device or substitute for a licensed physician</li>
                  <li>Not intended for acute emergencies, trauma, or severe febrile illness self-care</li>
                  <li>Never fabricates dosages or suppresses contraindication warnings</li>
                </ul>
              </div>
            </div>
          </div>

          <div class="about-section" style="max-width: var(--max-width-reading);">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:var(--space-2); margin-bottom:var(--space-4);">
              <h2 style="margin:0;">Architecture &amp; Safety Highlights</h2>
              <button type="button" class="btn btn-secondary btn-sm" id="toggle-all-accordions-btn">Expand all</button>
            </div>
            ${Components.accordion('about-diff', '115-Disease Weighted Differential Engine',
              `<p>Scores entered symptoms against characteristic markers (3.5 weight), common symptoms (2.0 weight), less common symptoms (0.8 weight), and synergistic clinical clusters while penalizing explicitly negated symptoms.</p>`, true
            )}
            ${Components.accordion('about-kb', 'Curated Pharmacopoeia Ingestion',
              `<p>61 structured records preserved in SQLite with full source attributions, plant parts, preparation methods, and safety findings.</p>`
            )}
            ${Components.accordion('about-retrieval', 'Hybrid BM25 + FAISS Retrieval',
              `<p>Combines exact lexical matching (Okapi BM25) with 384-dimensional normalized MiniLM-L6-v2 embeddings in FAISS using Reciprocal Rank Fusion.</p>`
            )}
            ${Components.accordion('about-safety', 'Deterministic Safety & Red-Flag Layer',
              `<p>Scans submissions for acute emergency keywords (e.g., chest pain, severe bleeding, difficulty breathing) and attaches herb contraindications independently of synthesis templates.</p>`
            )}
          </div>

          <div class="about-section">
            <div class="card" style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:var(--space-4);">
              <div>
                <h3 style="font-size:var(--text-base); margin-bottom:4px;">Verification &amp; Developer Endpoints</h3>
                <p style="font-size:var(--text-xs); color:var(--text-secondary); margin:0;">Inspect live OpenAPI documentation or run the browser-based frontend unit test suite.</p>
              </div>
              <div style="display:flex; gap:var(--space-2); flex-wrap:wrap;">
                <a href="http://localhost:8000/docs" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">FastAPI Docs ${Icons.externalLink}</a>
                <a href="tests/test.html" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">Frontend Tests ${Icons.externalLink}</a>
              </div>
            </div>
          </div>
        </div>
      </section>
    `;

    this._bindAccordions(container);

    const toggleAllBtn = container.querySelector('#toggle-all-accordions-btn');
    if (toggleAllBtn) {
      let allOpen = false;
      toggleAllBtn.addEventListener('click', () => {
        allOpen = !allOpen;
        container.querySelectorAll('.accordion-trigger').forEach(trigger => {
          const content = container.querySelector(`#${trigger.getAttribute('aria-controls')}`);
          trigger.setAttribute('aria-expanded', String(allOpen));
          if (content) content.classList.toggle('open', allOpen);
        });
        toggleAllBtn.textContent = allOpen ? 'Collapse all' : 'Expand all';
      });
    }
  },

  // ══════════════════════════════════════════════════
  // INTERACTION BINDINGS & MICRO-INTERACTIONS
  // ══════════════════════════════════════════════════

  _bindSymptomForm(container) {
    const form = container.querySelector('#symptom-form');
    const input = container.querySelector('#symptom-input');
    const errorEl = container.querySelector('#symptom-error');
    const clearBtn = container.querySelector('#symptom-clear-btn');
    const charCountEl = container.querySelector('#symptom-char-count');
    const previewEl = container.querySelector('#live-extract-preview');
    const chipBtns = container.querySelectorAll('.symptom-chip-btn');
    const presetBtns = container.querySelectorAll('.preset-btn');
    const rerunBtns = container.querySelectorAll('.js-rerun-query');
    const clearRecentBtn = container.querySelector('#clear-recent-btn');

    if (!form || !input) return;

    let extractTimer = null;

    const syncChipsFromText = () => {
      const lower = input.value.toLowerCase();
      chipBtns.forEach(chip => {
        const active = lower.includes((chip.dataset.symptom || '').toLowerCase());
        chip.classList.toggle('active', active);
        chip.setAttribute('aria-pressed', String(active));
        const addIcon = chip.querySelector('.chip-icon-add');
        const activeIcon = chip.querySelector('.chip-icon-active');
        if (addIcon) addIcon.style.display = active ? 'none' : 'inline';
        if (activeIcon) activeIcon.style.display = active ? 'inline-flex' : 'none';
      });
    };

    const scheduleExtractPreview = () => {
      if (!previewEl) return;
      clearTimeout(extractTimer);
      const val = input.value.trim();
      if (val.length < 5) {
        previewEl.style.display = 'none';
        return;
      }
      extractTimer = setTimeout(async () => {
        const extracted = await AyurService.extractSymptoms(val);
        if (!extracted || extracted.length === 0 || input.value.trim() !== val) {
          if (val.length < 5) previewEl.style.display = 'none';
          return;
        }
        previewEl.innerHTML = `
          <span class="live-extract-label">Detected:</span>
          ${extracted.slice(0, 6).map(s => Components.symptomLabel(s)).join('')}
        `;
        previewEl.style.display = 'flex';
      }, 320);
    };

    const updateInputState = () => {
      const len = input.value.length;
      if (charCountEl) charCountEl.textContent = `${len} / 500`;
      if (clearBtn) clearBtn.style.display = len > 0 ? 'inline-flex' : 'none';
      syncChipsFromText();
      scheduleExtractPreview();
    };

    // Preset clinical cases
    presetBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        input.value = btn.dataset.preset;
        if (errorEl) errorEl.style.display = 'none';
        input.classList.remove('has-error');
        updateInputState();
        input.focus();
      });
    });

    // Recent queries recall
    rerunBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        input.value = btn.dataset.query;
        updateInputState();
        form.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
      });
    });

    if (clearRecentBtn) {
      clearRecentBtn.addEventListener('click', () => {
        sessionStorage.removeItem(this._recentKey);
        const box = container.querySelector('#recent-queries-box');
        if (box) box.remove();
        this.showToast('Recent assessment history cleared');
      });
    }

    // Chip toggle interactions
    chipBtns.forEach(chip => {
      chip.addEventListener('click', () => {
        const symptom = chip.dataset.symptom;
        const isActive = chip.classList.contains('active');
        if (isActive) {
          const escaped = symptom.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
          const regex = new RegExp(`\\b${escaped}\\b,?\\s*`, 'gi');
          input.value = input.value.replace(regex, '').replace(/,\s*,/g, ',').replace(/^,\s*|,\s*$/g, '').trim();
        } else {
          const current = input.value.trim();
          input.value = current ? `${current}, ${symptom.toLowerCase()}` : symptom.toLowerCase();
        }
        if (errorEl) errorEl.style.display = 'none';
        input.classList.remove('has-error');
        updateInputState();
        input.focus();
      });
    });

    input.addEventListener('input', () => {
      updateInputState();
      if (errorEl && errorEl.style.display !== 'none') {
        errorEl.style.display = 'none';
        input.classList.remove('has-error');
      }
    });

    // Ctrl+Enter shortcut
    input.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        form.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
      }
    });

    if (clearBtn) {
      clearBtn.addEventListener('click', () => {
        input.value = '';
        if (previewEl) previewEl.style.display = 'none';
        if (errorEl) errorEl.style.display = 'none';
        input.classList.remove('has-error');
        updateInputState();
        input.focus();
      });
    }

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const text = input.value.trim();

      if (!text || text.length < 5) {
        errorEl.innerHTML = `${Icons.alertCircle} <span>Please provide a symptom description of at least 5 characters.</span>`;
        errorEl.style.display = 'flex';
        input.classList.add('has-error');
        input.focus();
        return;
      }

      const main = document.getElementById('main-content');
      main.innerHTML = Components.loadingState();

      try {
        const response = await AyurService.submitSymptoms({ rawText: text });
        window._lastResponse = response;
        window._lastQuery = text;
        this._saveRecentQuery(text, response.primaryDiagnosis ? response.primaryDiagnosis.diseaseName : null);
        if (window.location.hash !== '#/results') {
          window.history.replaceState(null, '', '#/results');
        }
        Pages.renderResults(main, response);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      } catch {
        main.innerHTML = `
          <div class="container" style="padding: var(--space-10) 0;">
            ${Components.errorState('Could not connect to the retrieval service. Please try again.')}
          </div>
        `;
        const retryBtn = main.querySelector('#error-retry-btn');
        if (retryBtn) {
          retryBtn.addEventListener('click', () => {
            window._refineQueryText = text;
            window.location.hash = '#/';
          });
        }
      }
    });

    updateInputState();
  },

  _bindResultsInteractions(container, response) {
    // Refine query preserves user's entered text!
    const refineBtn = container.querySelector('#refine-query-btn');
    if (refineBtn) {
      refineBtn.addEventListener('click', () => {
        window._refineQueryText = response.originalText || window._lastQuery || '';
        window.location.hash = '#/';
      });
    }

    const emptyBackBtn = container.querySelector('#empty-back-btn');
    if (emptyBackBtn) {
      emptyBackBtn.addEventListener('click', () => {
        window._refineQueryText = response.originalText || window._lastQuery || '';
        window.location.hash = '#/';
      });
    }

    const retryBtn = container.querySelector('#error-retry-btn');
    if (retryBtn) {
      retryBtn.addEventListener('click', () => {
        window._refineQueryText = response.originalText || window._lastQuery || '';
        window.location.hash = '#/';
      });
    }

    // Print report button
    const printBtn = container.querySelector('#print-report-btn');
    if (printBtn) {
      printBtn.addEventListener('click', () => window.print());
    }

    // Copy clinical summary button
    const copySummaryBtn = container.querySelector('#copy-summary-btn');
    if (copySummaryBtn) {
      copySummaryBtn.addEventListener('click', () => {
        const primary = response.primaryDiagnosis;
        const lines = [
          `AyurVidya Assessment Summary`,
          `Query: ${response.originalText}`,
          primary ? `Primary Consideration: ${primary.diseaseName} (${primary.matchPercentage}% match)` : '',
          primary && primary.recommendedDiagnosticTests ? `Tests to Discuss: ${primary.recommendedDiagnosticTests.join(', ')}` : '',
          `Top Remedies: ${(response.records || []).slice(0, 3).map(r => r.commonName).join(', ')}`,
          `Note: Educational reference only; consult a qualified physician.`,
        ].filter(Boolean).join('\n');
        this._copyText(lines, copySummaryBtn, 'Assessment summary copied');
      });
    }

    // Mobile collapsible safety sidebar
    const mobileSafetyBtn = container.querySelector('#mobile-safety-toggle');
    const sidebarEl = container.querySelector('#results-sidebar');
    if (mobileSafetyBtn && sidebarEl) {
      mobileSafetyBtn.addEventListener('click', () => {
        const collapsed = sidebarEl.classList.toggle('mobile-collapsed');
        mobileSafetyBtn.setAttribute('aria-expanded', String(!collapsed));
      });
    }

    // Secondary differential candidate accordions
    container.querySelectorAll('.diff-candidate-trigger').forEach(btn => {
      btn.addEventListener('click', () => {
        const target = container.querySelector(`#${btn.getAttribute('aria-controls')}`);
        const expanded = btn.getAttribute('aria-expanded') === 'true';
        btn.setAttribute('aria-expanded', String(!expanded));
        if (target) target.classList.toggle('open', !expanded);
      });
    });

    // Copy follow-up questions
    const copyQuestionsBtn = container.querySelector('.js-copy-questions');
    if (copyQuestionsBtn) {
      copyQuestionsBtn.addEventListener('click', () => {
        this._copyText(`Questions for my doctor:\n• ${copyQuestionsBtn.dataset.questions}`, copyQuestionsBtn, 'Doctor questions copied');
      });
    }

    // Filter & Sort toolbar
    const filterBtns = container.querySelectorAll('.filter-btn');
    const sortSelect = container.querySelector('#results-sort-select');
    const recordsList = container.querySelector('#results-records-list');
    const countLabel = container.querySelector('#visible-remedies-count');

    const applyFilterAndSort = () => {
      if (!recordsList) return;
      const activeBtn = container.querySelector('.filter-btn.active');
      const filterType = activeBtn ? activeBtn.dataset.filter : 'all';
      const sortBy = sortSelect ? sortSelect.value : 'relevance';
      const cards = Array.from(recordsList.querySelectorAll('.result-record'));

      cards.sort((a, b) => {
        if (sortBy === 'name') {
          return (a.dataset.name || '').localeCompare(b.dataset.name || '');
        }
        if (sortBy === 'sources') {
          return Number(b.dataset.sourcesCount || 0) - Number(a.dataset.sourcesCount || 0);
        }
        return Number(a.dataset.index || 0) - Number(b.dataset.index || 0);
      });
      cards.forEach(c => recordsList.appendChild(c));

      let visibleCount = 0;
      cards.forEach(card => {
        let show = true;
        if (filterType === 'high-relevance') show = card.dataset.highRelevance === 'true';
        else if (filterType === 'has-quantity') show = card.dataset.hasQuantity === 'true';
        else if (filterType === 'has-safety') show = card.dataset.hasSafety === 'true';
        card.classList.toggle('hidden-by-filter', !show);
        if (show) visibleCount += 1;
      });

      if (countLabel) {
        countLabel.textContent = `Showing ${visibleCount} of ${cards.length}`;
      }
    };

    filterBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        filterBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        applyFilterAndSort();
      });
    });

    if (sortSelect) {
      sortSelect.addEventListener('change', applyFilterAndSort);
    }

    // Copy Citation buttons
    container.querySelectorAll('.js-copy-citation').forEach(copyBtn => {
      copyBtn.addEventListener('click', () => {
        this._copyText(copyBtn.dataset.citation, copyBtn, 'Citation copied to clipboard');
      });
    });

    // Clinical Red-Flag Screener Checkboxes
    const screener = container.querySelector('#red-flag-screener');
    if (screener) {
      const checkboxes = screener.querySelectorAll('.screener-checkbox');
      const statusBox = screener.querySelector('#screener-status');
      checkboxes.forEach(cb => {
        cb.addEventListener('change', () => {
          const checkedCount = Array.from(checkboxes).filter(c => c.checked).length;
          if (checkedCount > 0) {
            statusBox.innerHTML = `
              <div class="notice notice-danger" style="padding: var(--space-2) var(--space-3); font-size: var(--text-xs); margin-bottom:0;">
                <div class="notice-icon" style="width:16px; height:16px;">${Icons.alertCircle}</div>
                <div class="notice-content">
                  <strong>Urgent Medical Care Advised:</strong> ${checkedCount} red-flag sign${checkedCount > 1 ? 's' : ''} checked. Do not rely on home remedies; seek prompt medical evaluation.
                </div>
              </div>
            `;
          } else {
            statusBox.innerHTML = `
              <div class="notice" style="padding: var(--space-2) var(--space-3); font-size: var(--text-xs); margin-bottom:0;">
                <div class="notice-icon" style="width:16px; height:16px;">${Icons.check}</div>
                <div class="notice-content">No emergency red-flags selected. Continue reviewing clinical considerations carefully.</div>
              </div>
            `;
          }
        });
      });
    }

    // Smooth Evidence & Safety toggles
    container.querySelectorAll('.evidence-toggle-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const recordId = btn.dataset.recordId;
        const panel = container.querySelector(`#evidence-${recordId}`);
        const isOpen = panel.classList.contains('open');
        panel.classList.toggle('open', !isOpen);
        btn.setAttribute('aria-expanded', String(!isOpen));
        btn.innerHTML = isOpen
          ? `${Icons.fileText} <span>View source record</span>`
          : `${Icons.chevronDown} <span>Hide source record</span>`;
      });
    });

    container.querySelectorAll('.safety-toggle-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const recordId = btn.dataset.recordId;
        const panel = container.querySelector(`#safety-${recordId}`);
        const isOpen = panel.classList.contains('open');
        panel.classList.toggle('open', !isOpen);
        btn.setAttribute('aria-expanded', String(!isOpen));
      });
    });
  },

  _bindAccordions(container) {
    container.querySelectorAll('.accordion-trigger').forEach(trigger => {
      trigger.addEventListener('click', () => {
        const content = container.querySelector(`#${trigger.getAttribute('aria-controls')}`);
        const isExpanded = trigger.getAttribute('aria-expanded') === 'true';
        trigger.setAttribute('aria-expanded', String(!isExpanded));
        if (content) content.classList.toggle('open', !isExpanded);
      });
    });
  },

  async _copyText(text, btnEl, toastMsg) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
      } else {
        const ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
      }
      if (btnEl) {
        const origHtml = btnEl.innerHTML;
        btnEl.classList.add('copied');
        btnEl.innerHTML = `${Icons.check} <span>Copied!</span>`;
        setTimeout(() => {
          btnEl.classList.remove('copied');
          btnEl.innerHTML = origHtml;
        }, 1800);
      }
      this.showToast(toastMsg || 'Copied to clipboard');
    } catch (err) {
      console.error('Copy failed:', err);
    }
  },

  showToast(message) {
    let container = document.getElementById('toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toast-container';
      container.className = 'toast-container';
      document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.setAttribute('role', 'status');
    toast.innerHTML = `${Icons.check} <span>${Components.escape(message)}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transition = 'opacity 160ms ease';
      setTimeout(() => toast.remove(), 170);
    }, 2200);
  },
};
