/* ============================================================
   PAGES — Full page rendering and interaction logic
   Palette: #2a90b8 (Cerulean Primary), #badeed (Powder Blue), #f56477 (Coral Accent)
   Strictly NO gradients, solid surfaces, restrained shadows (max 2 types)
   ============================================================ */

const Pages = {

  // ══════════════════════════════════════════════════
  // HOME PAGE
  // ══════════════════════════════════════════════════
  async renderHome(container) {
    const chips = await AyurService.getSymptomSuggestions();

    container.innerHTML = `
      <!-- Editorial Hero -->
      <section class="hero-editorial" aria-label="Introduction">
        <div class="container">
          <div class="hero-content">
            <span class="hero-tag">Clinical &amp; Traditional Evidence Research</span>
            <h1 class="hero-headline">Explore documented Ayurvedic home-remedy information based on your symptoms</h1>
            <p class="hero-subtitle">Search a curated knowledge base of traditional Ayurvedic remedies, backed by documented sources, safety contraindications, and evidence ranking.</p>
            ${Components.symptomPanel({ showChips: true, chipsList: chips })}
            <div class="hero-notice">
              ${Components.prototypeNotice()}
            </div>
            <p class="hero-methodology-link">
              <a href="#/methodology">Learn about our retrieval methodology and knowledge sources &rarr;</a>
            </p>
          </div>
        </div>
      </section>

      <!-- How It Works -->
      <section class="how-it-works" aria-label="How it works">
        <div class="container">
          <h2 class="how-it-works-title">How the retrieval pipeline works</h2>
          <div class="process-steps">
            ${Components.processStep(1, 'Describe symptoms', 'Enter a plain-language description of what you are experiencing. Natural Language Processing extracts and normalizes key symptom terms.')}
            <div class="process-connector" aria-hidden="true">${Icons.arrowRight}</div>
            ${Components.processStep(2, 'Semantic search &amp; retrieval', 'Your description is matched against a curated knowledge base using Sentence Transformers and FAISS to find conceptually relevant traditional records.')}
            <div class="process-connector" aria-hidden="true">${Icons.arrowRight}</div>
            ${Components.processStep(3, 'Review sources &amp; safety', 'Each result shows documented traditional uses, preparation methods, source database attributions, and clinical safety contraindications.')}
          </div>
        </div>
      </section>

      <!-- Knowledge Sources Overview -->
      <section class="section" aria-label="Knowledge sources">
        <div class="container">
          <div class="split-editorial">
            <div>
              <h2 style="margin-bottom: var(--space-3);">Curated knowledge sources</h2>
              <p style="color: var(--text-secondary); max-width: 28rem; line-height: 1.6;">
                This prototype draws directly from publicly documented Ayurvedic databases maintained by research institutions and government bodies. No claims are fabricated.
              </p>
            </div>
            <div>
              <ul class="sources-list">
                <li class="source-item">
                  <div class="source-icon-wrapper">${Icons.database}</div>
                  <div class="source-info">
                    <h3>IMPPAT 2.0</h3>
                    <p>Indian Medicinal Plants, Phytochemistry and Therapeutics — curated database from IMSc, Chennai.</p>
                    <a href="https://cb.imsc.res.in/imppat/" target="_blank" rel="noopener noreferrer">Visit IMPPAT database ${Icons.externalLink}</a>
                  </div>
                </li>
                <li class="source-item">
                  <div class="source-icon-wrapper">${Icons.book}</div>
                  <div class="source-info">
                    <h3>CCRAS</h3>
                    <p>Central Council for Research in Ayurvedic Sciences — research monographs and clinical databases.</p>
                    <a href="https://ccras.nic.in/" target="_blank" rel="noopener noreferrer">Visit CCRAS portal ${Icons.externalLink}</a>
                  </div>
                </li>
                <li class="source-item">
                  <div class="source-icon-wrapper">${Icons.bookOpen}</div>
                  <div class="source-info">
                    <h3>AYUSH Research Portal</h3>
                    <p>Ministry of AYUSH — traditional formulation references and peer-reviewed research records.</p>
                    <a href="https://ayushportal.nic.in/" target="_blank" rel="noopener noreferrer">Visit AYUSH Research Portal ${Icons.externalLink}</a>
                  </div>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </section>
    `;

    this._bindSymptomForm(container);
  },

  // ══════════════════════════════════════════════════
  // EXPLORE REMEDIES PAGE
  // ══════════════════════════════════════════════════
  async renderExplore(container) {
    const chips = await AyurService.getSymptomSuggestions();

    container.innerHTML = `
      <div class="explore-header">
        <div class="container">
          <h1>Explore Documented Remedies</h1>
          <p>Search the Ayurvedic knowledge base by describing your symptoms. Results are drawn directly from documented traditional databases.</p>
        </div>
      </div>
      <div class="explore-body">
        <div class="container">
          ${Components.symptomPanel({ showChips: true, chipsList: chips })}
          <div style="margin-top: var(--space-6); max-width: 42rem;">
            ${Components.prototypeNotice()}
          </div>
        </div>
      </div>
    `;

    this._bindSymptomForm(container);
  },

  // ══════════════════════════════════════════════════
  // RESULTS VIEW
  // ══════════════════════════════════════════════════
  renderResults(container, response) {
    if (response.status === 'error') {
      container.innerHTML = `
        <div class="results-header">
          <div class="container">
            ${Components.errorState(response.errorMessage || 'An unexpected error occurred.')}
          </div>
        </div>
      `;
      this._bindResultsInteractions(container, response);
      return;
    }

    if (response.status === 'no_results' || response.records.length === 0) {
      container.innerHTML = `
        <div class="container">
          <div style="padding: var(--space-8) 0;">
            ${Components.emptyState({
              title: 'No matching records found',
              description: 'We could not find documented records matching your description. Try rephrasing your symptoms or using different terms.'
            })}
          </div>
        </div>
      `;
      this._bindResultsInteractions(container, response);
      return;
    }

    // Build symptoms chips
    const symptomsHtml = response.normalizedSymptoms.length > 0
      ? `<div class="results-symptoms">${response.normalizedSymptoms.map(s => Components.symptomLabel(s)).join('')}</div>`
      : '';

    // Collect all safety findings across records for sidebar
    const allSafetyFindings = response.records.flatMap(r => r.safetyFindings);
    const highSeverity = allSafetyFindings.filter(f => f.severity === 'high');

    container.innerHTML = `
      <!-- Results Header -->
      <section class="results-header">
        <div class="container">
          ${response.isDemoData ? Components.demoBanner() : ''}
          <div class="results-summary" style="margin-top: ${response.isDemoData ? 'var(--space-5)' : '0'};">
            <div class="results-query-section">
              <div class="results-query-label">Your symptom description</div>
              <p class="results-query-text">"${Components.escape(response.originalText)}"</p>
              ${symptomsHtml}
            </div>
            <div class="results-actions">
              <button class="btn btn-secondary btn-sm" id="refine-query-btn">
                ${Icons.edit}
                <span>Refine query</span>
              </button>
            </div>
          </div>
          <div class="results-meta" style="margin-top: var(--space-4);">
            <div class="results-meta-item">
              ${Icons.book}
              <span>${response.totalResults} record${response.totalResults !== 1 ? 's' : ''} retrieved</span>
            </div>
            ${response.retrievalMethod ? `
              <div class="results-meta-item">
                <span>Method: <strong>${Components.escape(response.retrievalMethod)}</strong></span>
              </div>
            ` : ''}
            ${response.isDemoData ? `<span class="demo-indicator">Demo data</span>` : ''}
          </div>
        </div>
      </section>

      <!-- Results Body -->
      <section class="results-body" aria-label="Retrieved records">
        <div class="container">
          <div class="results-layout">
            <!-- Main Results Column -->
            <div class="results-main">
              <!-- Clinical Syndrome Alert Banner (if multi-symptom disease cluster matched) -->
              ${response.syndromeAlert ? Components.syndromeAlertBanner(response.syndromeAlert) : ''}

              <!-- 100-Disease Weighted Differential Diagnosis Engine Section -->
              ${response.differentialDiagnoses && response.differentialDiagnoses.length > 0 ? Components.differentialDiagnosisSection(response.differentialDiagnoses, response.primaryDiagnosis, response.followUpQuestions, response.clinicalSummary) : ''}

              <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: var(--space-3); margin-bottom: var(--space-4);">
                <h2 style="font-size: var(--text-h3); margin: 0;">
                  ${response.syndromeAlert ? 'Documented Supportive Remedies (Under Medical Direction)' : 'Retrieved traditional remedies'}
                </h2>
              </div>

              <!-- Interactive Filter Toolbar -->
              ${Components.filterToolbar(response.records)}

              <!-- Remedy Record Cards -->
              <div id="results-records-list">
                ${response.records.map((record, i) => Components.resultRecord(record, i)).join('')}
              </div>
            </div>

            <!-- Sidebar: Clinical Screener & Safety -->
            <aside class="results-sidebar" aria-label="Safety and evidence summary">
              <!-- Interactive Clinical Red-Flag Screener -->
              ${Components.redFlagScreener()}

              <!-- Safety Summary -->
              <div class="safety-panel" style="margin-bottom: var(--space-5);">
                <div class="safety-header">
                  ${Icons.shield}
                  <span>Safety &amp; Clinical Guidance</span>
                </div>
                <div class="safety-body">
                  ${highSeverity.length > 0 ? `
                    <div class="notice notice-danger" style="margin-bottom: var(--space-4);">
                      <div class="notice-icon">${Icons.alertCircle}</div>
                      <div class="notice-content">
                        <span class="notice-title">${highSeverity.length} high-priority safety note${highSeverity.length !== 1 ? 's' : ''}</span>
                        <span>Specific contraindications exist for these remedies. Review each card's safety notes carefully.</span>
                      </div>
                    </div>
                  ` : ''}
                  <div class="notice notice-info">
                    <div class="notice-icon">${Icons.info}</div>
                    <div class="notice-content">
                      This research tool organizes documented traditional uses. It does not diagnose health conditions or substitute for professional medical care.
                    </div>
                  </div>
                  <div style="margin-top: var(--space-4); padding-top: var(--space-4); border-top: 1px solid var(--border-light);">
                    <p style="font-size: var(--text-xs); color: var(--text-secondary); line-height: 1.5;">
                      In case of severe difficulty breathing, acute pain, or suspected allergic reactions, contact local emergency services immediately.
                    </p>
                  </div>
                </div>
              </div>

              <!-- Sources Summary -->
              <div class="card">
                <div class="card-header">
                  <h3 class="card-title" style="font-size: var(--text-base);">Evidence Grounding</h3>
                </div>
                <div class="card-body">
                  <p style="margin-bottom: var(--space-3); font-size: var(--text-xs); line-height: 1.5;">
                    Every record includes primary source attributions from IMPPAT 2.0, CCRAS, and the AYUSH Research Portal.
                  </p>
                  <p style="font-size: var(--text-xs); color: var(--text-tertiary); line-height: 1.5;">
                    Use the "Copy" button in any record's source details to cite the verified reference in your research.
                  </p>
                </div>
              </div>
            </aside>
          </div>
        </div>
      </section>
    `;

    this._bindResultsInteractions(container, response);
  },

  // ══════════════════════════════════════════════════
  // SOURCES & METHODOLOGY PAGE
  // ══════════════════════════════════════════════════
  renderMethodology(container) {
    const stages = [
      {
        title: 'Data collection from documented sources',
        desc: 'Curated records are gathered from publicly available Ayurvedic knowledge bases including IMPPAT 2.0, CCRAS databases, and the AYUSH Research Portal. Each entry preserves its original database record ID.',
        status: 'planned',
      },
      {
        title: 'Data cleaning and botanical normalization',
        desc: 'Raw records are normalized to standard botanical binomial nomenclature, removing duplicate plant entries and indexing Ayurvedic synonyms (Sanskrit, Hindi, regional). Provenance is preserved so every claim is traceable.',
        status: 'planned',
      },
      {
        title: 'NLP-based symptom extraction & standardization',
        desc: 'Natural language input is processed through entity extraction models to recognize symptom phrases (e.g. "dry cough at night") and map them to standard terminology in the Ayurvedic diagnostic ontology.',
        status: 'planned',
      },
      {
        title: 'Keyword / BM25 baseline retrieval',
        desc: 'Term-frequency BM25 retrieval serves as an experimental baseline, matching exact symptom vocabulary to compare against vector semantic search.',
        status: 'planned',
      },
      {
        title: 'Sentence Transformers & FAISS semantic vector search',
        desc: 'Dense embeddings generated via Sentence Transformers capture conceptual meaning. Facebook AI Similarity Search (FAISS) enables sub-millisecond retrieval of remedies even when user queries use non-technical phrasing.',
        status: 'planned',
      },
      {
        title: 'Evidence-aware ranking & confidence scoring',
        desc: 'Retrieved candidates are ranked based on a composite score: semantic similarity, source database credibility, and completeness of documented preparation details.',
        status: 'planned',
      },
      {
        title: 'RAG-based evidence synthesis',
        desc: 'Retrieval-Augmented Generation synthesizes clear explanations grounded strictly in the retrieved source passages. Uncited statements are explicitly restricted by system prompts.',
        status: 'planned',
      },
      {
        title: 'Rule-based safety & contraindication filter',
        desc: 'An independent deterministic safety engine inspects retrieved remedies against pediatric, pregnancy, and drug-interaction contraindication rules prior to displaying recommendations.',
        status: 'planned',
      },
      {
        title: 'Benchmark evaluation & clinical verification',
        desc: 'Retrieval accuracy will be quantitatively measured using Precision@K, Recall@K, Mean Reciprocal Rank (MRR), and Citation Fidelity benchmarks.',
        status: 'planned',
      },
    ];

    container.innerHTML = `
      <div class="methodology-hero">
        <div class="container">
          <h1>Sources &amp; Methodology</h1>
          <p>A rigorous explanation of the proposed multi-stage semantic retrieval pipeline, knowledge sources, and evaluation framework.</p>
        </div>
      </div>

      <div class="methodology-body">
        <div class="container">
          <!-- Knowledge Sources Section -->
          <div class="methodology-section">
            <h2>Primary Knowledge Sources</h2>
            <div class="two-col-wide-narrow">
              <div>
                <p style="color: var(--text-secondary); line-height: 1.6;">
                  The knowledge base is built from verified public repositories. All factual statements retain explicit database IDs and original publication sources.
                </p>
                <ul class="sources-list" style="margin-top: var(--space-4);">
                  <li class="source-item">
                    <div class="source-icon-wrapper">${Icons.database}</div>
                    <div class="source-info">
                      <h3>IMPPAT 2.0</h3>
                      <p>Indian Medicinal Plants, Phytochemistry and Therapeutics. Maintained by IMSc Chennai. Provides botanical names, phytochemical composition, and therapeutic traditional uses.</p>
                      <a href="https://cb.imsc.res.in/imppat/" target="_blank" rel="noopener noreferrer">Visit IMPPAT Database ${Icons.externalLink}</a>
                    </div>
                  </li>
                  <li class="source-item">
                    <div class="source-icon-wrapper">${Icons.book}</div>
                    <div class="source-info">
                      <h3>CCRAS Research Monograph Series</h3>
                      <p>Central Council for Research in Ayurvedic Sciences (Ministry of AYUSH). Reference monographs on single herbs, classical formulations, and traditional preparations.</p>
                      <a href="https://ccras.nic.in/" target="_blank" rel="noopener noreferrer">Visit CCRAS ${Icons.externalLink}</a>
                    </div>
                  </li>
                  <li class="source-item">
                    <div class="source-icon-wrapper">${Icons.bookOpen}</div>
                    <div class="source-info">
                      <h3>AYUSH Research Portal</h3>
                      <p>Central research portal cataloging published clinical studies, traditional pharmacopoeia entries, and evidence monographs.</p>
                      <a href="https://ayushportal.nic.in/" target="_blank" rel="noopener noreferrer">Visit AYUSH Research Portal ${Icons.externalLink}</a>
                    </div>
                  </li>
                </ul>
              </div>
              <div>
                <div class="notice notice-info">
                  <div class="notice-icon">${Icons.info}</div>
                  <div class="notice-content">
                    <span class="notice-title">Grounding Principles</span>
                    <span>No remedy text or dosage is fabricated. Every record explicitly displays whether preparation quantities are documented, missing, or conflicting across original publications.</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Proposed Pipeline -->
          <div class="methodology-section">
            <h2>Proposed Retrieval Pipeline</h2>
            <p style="color: var(--text-secondary); margin-bottom: var(--space-6); max-width: var(--max-width-reading); line-height: 1.6;">
              The planned system integrates natural language understanding, dense vector retrieval, and deterministic safety checks. The current implementation status of each stage is indicated below:
            </p>
            ${stages.map((stage, i) => Components.pipelineStep(i + 1, stage.title, stage.desc, stage.status)).join('')}
          </div>

          <!-- Retrieval Comparison Strategy -->
          <div class="methodology-section">
            <h2>Retrieval Strategy Comparison</h2>
            <p style="color: var(--text-secondary); margin-bottom: var(--space-6); max-width: var(--max-width-reading); line-height: 1.6;">
              To validate the benefit of dense semantic retrieval, the research project evaluates three competing approaches:
            </p>
            <table>
              <thead>
                <tr>
                  <th>Method</th>
                  <th>Mechanism</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Keyword / BM25</strong></td>
                  <td>Term-frequency matching. Highly sensitive to exact wording; fails when vernacular synonyms are used.</td>
                  <td>${Components.statusBadge('planned')}</td>
                </tr>
                <tr>
                  <td><strong>Semantic Retrieval (FAISS)</strong></td>
                  <td>Dense embedding similarity. Captures semantic intent and matches colloquial phrases to classical terms.</td>
                  <td>${Components.statusBadge('planned')}</td>
                </tr>
                <tr>
                  <td><strong>Semantic + RAG</strong></td>
                  <td>Vector retrieval augmented with an LLM synthesizer that strictly cites retrieved passages for explanations.</td>
                  <td>${Components.statusBadge('planned')}</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Planned Evaluation Metrics -->
          <div class="methodology-section">
            <h2>Planned Evaluation Metrics</h2>
            <p style="color: var(--text-secondary); margin-bottom: var(--space-6); max-width: var(--max-width-reading); line-height: 1.6;">
              The retrieval pipeline will be benchmarked on standard information-retrieval and hallucination-detection metrics once the backend service is deployed:
            </p>
            <div class="research-metrics-grid">
              ${Components.metricCard('Precision@K', null, false)}
              ${Components.metricCard('Recall@K', null, false)}
              ${Components.metricCard('Mean Reciprocal Rank (MRR)', null, false)}
              ${Components.metricCard('Citation Attribution Fidelity', null, false)}
              ${Components.metricCard('Quantity Accuracy', null, false)}
              ${Components.metricCard('Hallucination Rate', null, false)}
            </div>
            <div class="notice notice-info" style="margin-top: var(--space-6);">
              <div class="notice-icon">${Icons.info}</div>
              <div class="notice-content">
                <span class="notice-title">Transparent Benchmarking</span>
                <span>Values will be populated as real model evaluation experiments are conducted on test query sets. No synthetic metrics are shown.</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    `;
  },

  // ══════════════════════════════════════════════════
  // ABOUT PAGE
  // ══════════════════════════════════════════════════
  renderAbout(container) {
    container.innerHTML = `
      <div class="about-hero">
        <div class="container">
          <h1>About AyurVidya</h1>
          <p>A research prototype exploring evidence-grounded retrieval techniques for traditional Ayurvedic knowledge systems.</p>
        </div>
      </div>

      <div class="about-body">
        <div class="container">
          <div class="about-section" style="max-width: var(--max-width-reading);">
            <h2>Project Overview</h2>
            <p style="color: var(--text-secondary); line-height: 1.6;">
              AyurVidya investigates how modern Information Retrieval (IR) and Retrieval-Augmented Generation (RAG) can bridge the gap between colloquial symptom queries and ancient traditional knowledge records preserved in structured research databases.
            </p>
            <p style="color: var(--text-secondary); line-height: 1.6;">
              Unlike commercial wellness chatbots that generate unverified claims, AyurVidya emphasizes provenance preservation, explicit missing-data warnings, and independent safety layers.
            </p>
          </div>

          <hr />

          <div class="about-section" style="max-width: var(--max-width-reading);">
            <h2>Project Scope and Boundaries</h2>
            <div style="display: grid; gap: var(--space-4);">
              <div class="card" style="border-left: 4px solid var(--color-primary-600);">
                <h4 style="color: var(--color-primary-800); margin-bottom: var(--space-2);">What this research project is</h4>
                <ul style="font-size: var(--text-sm); color: var(--text-secondary); line-height: 1.6;">
                  <li>An academic prototype examining dense embedding retrieval over structured traditional knowledge</li>
                  <li>An educational platform demonstrating citation grounding and evidence ranking</li>
                  <li>A transparent interface highlighting data completeness, sources, and safety contraindications</li>
                </ul>
              </div>
              <div class="card" style="border-left: 4px solid var(--color-accent-600);">
                <h4 style="color: var(--color-accent-800); margin-bottom: var(--space-2);">What this project is not</h4>
                <ul style="font-size: var(--text-sm); color: var(--text-secondary); line-height: 1.6;">
                  <li>Not a medical diagnostic service or clinical decision support tool</li>
                  <li>Not a substitute for consultation with a qualified Ayurvedic doctor or physician</li>
                  <li>Not a consumer store, commercial app, or unmonitored chatbot</li>
                </ul>
              </div>
            </div>
          </div>

          <hr />

          <div class="about-section" style="max-width: var(--max-width-reading);">
            <h2>Architecture Highlights</h2>
            ${Components.accordion('about-kb', 'Curated Knowledge Ingestion',
              `<p>Ingests records from IMPPAT 2.0, CCRAS, and AYUSH portals with full provenance tracking of botanical names, plant parts, preparations, and documented dosages.</p>`
            )}
            ${Components.accordion('about-retrieval', 'Vector Semantic Search via FAISS',
              `<p>Sentence Transformer embeddings allow matching natural phrasing to documented therapeutic indications without requiring users to know Sanskrit or botanical terms.</p>`
            )}
            ${Components.accordion('about-rag', 'Evidence-Grounded Synthesis',
              `<p>The generation layer is constrained to synthesize answers solely from retrieved passages. Statements without primary source support are suppressed.</p>`
            )}
            ${Components.accordion('about-safety', 'Deterministic Safety Architecture',
              `<p>A deterministic, rule-based clinical screener flags red-flag symptoms and evaluates contraindications independently of neural models.</p>`
            )}
          </div>
        </div>
      </div>
    `;

    this._bindAccordions(container);
  },

  // ══════════════════════════════════════════════════
  // INTERACTION BINDINGS & MICRO-ANIMATIONS
  // ══════════════════════════════════════════════════

  _bindSymptomForm(container) {
    const form = container.querySelector('#symptom-form');
    const input = container.querySelector('#symptom-input');
    const errorEl = container.querySelector('#symptom-error');
    const clearBtn = container.querySelector('#symptom-clear-btn');
    const charCountEl = container.querySelector('#symptom-char-count');
    const chipBtns = container.querySelectorAll('.symptom-chip-btn');

    if (!form || !input) return;

    // Helper to update character counter and clear button
    const updateInputState = () => {
      const len = input.value.length;
      if (charCountEl) {
        charCountEl.textContent = `${len} / 500`;
      }
      if (clearBtn) {
        clearBtn.style.display = len > 0 ? 'inline-flex' : 'none';
      }
    };

    // Chip click interactions
    chipBtns.forEach(chip => {
      chip.addEventListener('click', () => {
        const symptom = chip.dataset.symptom;
        const isActive = chip.classList.contains('active');
        const addIcon = chip.querySelector('.chip-icon-add');
        const activeIcon = chip.querySelector('.chip-icon-active');

        if (isActive) {
          chip.classList.remove('active');
          chip.setAttribute('aria-pressed', 'false');
          if (addIcon) addIcon.style.display = 'inline';
          if (activeIcon) activeIcon.style.display = 'none';
          // Remove from input
          const current = input.value;
          const regex = new RegExp(`\\b${symptom}\\b,?\\s*`, 'gi');
          input.value = current.replace(regex, '').replace(/^,\s*|,\s*$/g, '').trim();
        } else {
          chip.classList.add('active');
          chip.setAttribute('aria-pressed', 'true');
          if (addIcon) addIcon.style.display = 'none';
          if (activeIcon) activeIcon.style.display = 'inline-flex';
          // Append to input
          const current = input.value.trim();
          input.value = current ? `${current}, ${symptom.toLowerCase()}` : symptom.toLowerCase();
        }

        updateInputState();
        input.focus();
      });
    });

    // Real-time input listener
    input.addEventListener('input', () => {
      updateInputState();
      if (errorEl && errorEl.style.display !== 'none') {
        errorEl.style.display = 'none';
        input.classList.remove('has-error');
      }
    });

    // Clear button action
    if (clearBtn) {
      clearBtn.addEventListener('click', () => {
        input.value = '';
        chipBtns.forEach(c => {
          c.classList.remove('active');
          c.setAttribute('aria-pressed', 'false');
          const addIcon = c.querySelector('.chip-icon-add');
          const activeIcon = c.querySelector('.chip-icon-active');
          if (addIcon) addIcon.style.display = 'inline';
          if (activeIcon) activeIcon.style.display = 'none';
        });
        if (errorEl) {
          errorEl.style.display = 'none';
        }
        input.classList.remove('has-error');
        updateInputState();
        input.focus();
      });
    }

    // Form submission
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const text = input.value.trim();

      if (!text || text.length < 5) {
        errorEl.innerHTML = `${Icons.alertCircle} <span>Please provide a more detailed description of your symptoms (at least 5 characters).</span>`;
        errorEl.style.display = 'flex';
        input.classList.add('has-error');
        input.focus();
        return;
      }

      // Show skeleton loading state
      const main = document.getElementById('main-content');
      main.innerHTML = Components.loadingState();

      try {
        const response = await AyurService.submitSymptoms({ rawText: text });
        window._lastResponse = response;
        window._lastQuery = text;
        Pages.renderResults(main, response);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      } catch (error) {
        main.innerHTML = `
          <div class="container" style="padding: var(--space-10) 0;">
            ${Components.errorState('Could not connect to the retrieval service. Please try again.')}
          </div>
        `;
        const retryBtn = main.querySelector('#error-retry-btn');
        if (retryBtn) {
          retryBtn.addEventListener('click', () => {
            window.location.hash = '#/explore';
          });
        }
      }
    });

    updateInputState();
  },

  _bindResultsInteractions(container, response) {
    // Refine query button
    const refineBtn = container.querySelector('#refine-query-btn');
    if (refineBtn) {
      refineBtn.addEventListener('click', () => {
        window.location.hash = '#/explore';
      });
    }

    // Empty state back button
    const emptyBackBtn = container.querySelector('#empty-back-btn');
    if (emptyBackBtn) {
      emptyBackBtn.addEventListener('click', () => {
        window.location.hash = '#/explore';
      });
    }

    // Error retry button
    const retryBtn = container.querySelector('#error-retry-btn');
    if (retryBtn) {
      retryBtn.addEventListener('click', () => {
        window.location.hash = '#/explore';
      });
    }

    // Interactive Filter Toolbar
    const filterBtns = container.querySelectorAll('.filter-btn');
    const records = container.querySelectorAll('.result-record');
    filterBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        filterBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const filterType = btn.dataset.filter;

        records.forEach(card => {
          if (filterType === 'all') {
            card.classList.remove('hidden-by-filter');
          } else if (filterType === 'high-relevance') {
            if (card.dataset.highRelevance === 'true') {
              card.classList.remove('hidden-by-filter');
            } else {
              card.classList.add('hidden-by-filter');
            }
          } else if (filterType === 'has-quantity') {
            if (card.dataset.hasQuantity === 'true') {
              card.classList.remove('hidden-by-filter');
            } else {
              card.classList.add('hidden-by-filter');
            }
          }
        });
      });
    });

    // Interactive "Copy Citation" buttons
    container.querySelectorAll('.js-copy-citation').forEach(copyBtn => {
      copyBtn.addEventListener('click', async () => {
        const citationText = copyBtn.dataset.citation;
        try {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            await navigator.clipboard.writeText(citationText);
          } else {
            const ta = document.createElement('textarea');
            ta.value = citationText;
            document.body.appendChild(ta);
            ta.select();
            document.execCommand('copy');
            document.body.removeChild(ta);
          }

          copyBtn.classList.add('copied');
          copyBtn.innerHTML = `${Icons.check} <span>Copied!</span>`;
          Pages.showToast('Citation copied to clipboard');

          setTimeout(() => {
            copyBtn.classList.remove('copied');
            copyBtn.innerHTML = `${Icons.copy} <span>Copy</span>`;
          }, 2000);
        } catch (err) {
          console.error('Clipboard copy failed:', err);
        }
      });
    });

    // Interactive Clinical Red-Flag Screener Checkboxes
    const screener = container.querySelector('#red-flag-screener');
    if (screener) {
      const checkboxes = screener.querySelectorAll('.screener-checkbox');
      const statusBox = screener.querySelector('#screener-status');

      checkboxes.forEach(cb => {
        cb.addEventListener('change', () => {
          const checkedCount = Array.from(checkboxes).filter(c => c.checked).length;
          if (checkedCount > 0) {
            statusBox.innerHTML = `
              <div class="notice notice-danger" style="padding: var(--space-3) var(--space-4); font-size: var(--text-xs); margin-top: var(--space-3);">
                <div class="notice-icon" style="width:16px; height:16px;">${Icons.alertCircle}</div>
                <div class="notice-content">
                  <strong>Urgent Medical Attention Advised:</strong> One or more red-flag symptoms are selected. Ayurvedic home remedies are not appropriate for severe or emergency conditions. Please consult a healthcare professional immediately.
                </div>
              </div>
            `;
          } else {
            statusBox.innerHTML = `
              <div class="notice notice-info" style="padding: var(--space-3) var(--space-4); font-size: var(--text-xs); margin-top: var(--space-3);">
                <div class="notice-icon" style="width:16px; height:16px;">${Icons.check}</div>
                <div class="notice-content">No emergency red-flags selected. Suitable for reviewing documented mild home comforts.</div>
              </div>
            `;
          }
        });
      });
    }

    // Evidence toggle buttons (expand/collapse)
    container.querySelectorAll('.evidence-toggle-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const recordId = btn.dataset.recordId;
        const panel = container.querySelector(`#evidence-${recordId}`);
        const isOpen = panel.classList.contains('open');

        panel.classList.toggle('open');
        btn.setAttribute('aria-expanded', !isOpen);
        btn.innerHTML = isOpen
          ? `${Icons.fileText} <span>View source record</span>`
          : `${Icons.chevronDown} <span>Hide source record</span>`;
      });
    });

    // Safety toggle buttons (expand/collapse)
    container.querySelectorAll('.safety-toggle-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const recordId = btn.dataset.recordId;
        const panel = container.querySelector(`#safety-${recordId}`);
        const isOpen = panel.classList.contains('open');

        panel.classList.toggle('open');
        btn.setAttribute('aria-expanded', !isOpen);
      });
    });
  },

  _bindAccordions(container) {
    container.querySelectorAll('.accordion-trigger').forEach(trigger => {
      trigger.addEventListener('click', () => {
        const contentId = trigger.getAttribute('aria-controls');
        const content = container.querySelector(`#${contentId}`);
        const isExpanded = trigger.getAttribute('aria-expanded') === 'true';

        trigger.setAttribute('aria-expanded', !isExpanded);
        content.classList.toggle('open');
      });
    });
  },

  // Floating Toast Notification (Uses Type 2 Shadow)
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
    toast.innerHTML = `${Icons.check} <span>${this.escape(message)}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transition = 'opacity 200ms ease';
      setTimeout(() => toast.remove(), 200);
    }, 2400);
  },
};
