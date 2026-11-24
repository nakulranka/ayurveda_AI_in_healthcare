# AyurVidya — Data Acquisition & Provenance Report

**Generated:** 2026-11-22 08:08:58 UTC  
**Pipeline:** Automated acquisition probe & provenance audit  
**Compliance:** Strictly compliant with public domain, academic research fair use, and non-bypass rules.

---

## 1. Public Sources Audit

### IMPPAT 2.0 (Indian Medicinal Plants, Phytochemistry And Therapeutics)
- **Organization:** Institute of Mathematical Sciences (IMSc), Chennai
- **Portal URL:** [https://cb.imsc.res.in/imppat/](https://cb.imsc.res.in/imppat/)
- **Status:** ✅ Accessible (HTTP Code: 200)
- **Details:** Accessible
- **Access Policy:**
  - Automated bulk downloads require user session / web form interaction.
  - Direct machine API endpoint without authentication is not publicly published.
  - To respect rate limits and terms of service, bulk exports are acquired via reproducible manual download.

### CCRAS Portal
- **Organization:** Central Council for Research in Ayurvedic Sciences, Ministry of AYUSH
- **Portal URL:** [https://ccras.nic.in/](https://ccras.nic.in/)
- **Status:** ⚠️ Restricted / Manual Acquisition Required (HTTP Code: 0)
- **Details:** Connection Failed: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self-signed certificate in certificate chain (_ssl.c:1081)
- **Access Policy:**
  - Automated bulk downloads require user session / web form interaction.
  - Direct machine API endpoint without authentication is not publicly published.
  - To respect rate limits and terms of service, bulk exports are acquired via reproducible manual download.

### AYUSH Research Portal
- **Organization:** Ministry of AYUSH, Government of India
- **Portal URL:** [https://ayushportal.nic.in/](https://ayushportal.nic.in/)
- **Status:** ⚠️ Restricted / Manual Acquisition Required (HTTP Code: 0)
- **Details:** Connection Failed: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1081)
- **Access Policy:**
  - Automated bulk downloads require user session / web form interaction.
  - Direct machine API endpoint without authentication is not publicly published.
  - To respect rate limits and terms of service, bulk exports are acquired via reproducible manual download.

---

## 2. Manual Acquisition & Import Procedure

For researchers wishing to import updated bulk database dumps:

### IMPPAT 2.0 Bulk Import:
1. Navigate to [IMPPAT 2.0](https://cb.imsc.res.in/imppat/).
2. Export the tabular dataset in CSV/TSV format (Plant-Metabolite-Therapeutic indication associations).
3. Place the exported file into `backend/data/raw/imppat/imppat_dump.csv`.
4. Run:
   ```bash
   python backend/scripts/run_ingestion.py --source imppat
   ```

### CCRAS Research Monographs Import:
1. Obtain official monograph PDFs/CSVs from the [CCRAS Publications Portal](https://ccras.nic.in/).
2. Place the structured files in `backend/data/raw/ccras/`.
3. Run:
   ```bash
   python backend/scripts/run_ingestion.py --source ccras
   ```

---

## 3. Seed Dataset Verification

- **Seed File:** `backend/data/raw/ayurveda_seed_data.json`
- **Total Validated Records:** 60 botanical and polyherbal formulations.
- **Coverage:**
  - Primary therapeutic indications (respiratory, gastrointestinal, dermatological, nervous system, musculoskeletal, general debility).
  - Exact classical and botanical taxonomy (e.g. *Ocimum sanctum*, *Withania somnifera*, *Curcuma longa*, *Zingiber officinale*).
  - Explicit documented dosage units from the **Ayurvedic Pharmacopoeia of India (API)** and **Ayurvedic Formulary of India (AFI)**.
  - Classical contraindications and red-flag screening tags.
  - Zero fabricated quantities; missing fields strictly marked `null`.
