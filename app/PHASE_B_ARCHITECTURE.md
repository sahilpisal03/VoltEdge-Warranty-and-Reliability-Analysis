# VoltEdge — Phase B: Architecture & Environment Design

**Status:** Draft for Review — **No implementation started**  
**Date:** 2026-12-31  
**Project Root:** `C:\Users\WELCOME\OneDrive\Desktop\VoltEdge`  
**Application Folder:** `app/`  
**Disclosure:** VoltEdge is an independent portfolio demonstration using **synthetic data** only. It is not affiliated with, sponsored by, or derived from Eaton operational data.

---

## 1. Executive Summary

This document defines the architecture, data strategy, analytical contracts, filtering rules, survival-analysis methodology, dependency plan, and testing strategy for **VoltEdge — Reliability Intelligence Platform** before any application code is written.

Key architectural decisions:
- **Data source:** **CSV-first** (read-only access to the six core CSVs in `data/raw/`), with optional SQLite parity verification in tests. No external database, API, or paid service.
- **Separation of concerns:** All data loading, validation, reliability math, warranty math, survival modeling, and insight generation live in pure Python modules under `app/services/` with zero Streamlit UI dependencies so they are fully unit-testable with `pytest`.
- **Primary KM methodology:** Python/Lifelines censoring (`min(warranty_end_date, 2026-12-31)`), with the SQL 720-day-only alternative explicitly documented side-by-side (`0.0268 pp` difference at Day 720 overall; `0.0341 pp` MCB; `0.0000 pp` MCCB).
- **8D persistence:** Stateless in-session state (`st.session_state`) + **JSON export/import**, avoiding brittle reliance on Streamlit Community Cloud's ephemeral filesystem.
- **Minimal environment change:** Keep existing `.venv` scientific stack (`pandas 2.3.3`, `numpy 2.5.5`, `scipy 1.18.1`, `lifelines 0.30.3`, `pytest 9.2.0`) untouched; add only **`streamlit`** and **`plotly`** for Phase C.

---

## 2. Findings from the Two DOCX Reports

Both documents in `notebooks/docs/` were inspected and cross-checked against Phase A audit results.

### 2.1 `VoltEdge-EDA-Findings.docx` (9 pages)

| Topic | DOCX Claim | Verification vs Current Data | Action for App |
|---|---|---|---|
| Datasets used | Lists 5 datasets (omits `failure_mode_master.csv`) | 6 core CSVs exist in `data/raw/` | Load all 6 core CSVs |
| Claim approval split | "~80% approved, ~20% rejected" | Actual: **817 approved (87.47%), 117 rejected (12.53%)** | **Conflict.** Compute live from `warranty_claims.csv`; never reuse `80/20` |
| West region failure rate | "~350 failures, ~0.7% failure rate" | Actual overall raw rate is **2.97%** (`0.7%` appears to be a stale denominator or typo) | **Conflict.** Compute regional rates dynamically from `unit_registry` + `failure_events` |
| Product ID typo | Refers to `VE-MCG-016` | Actual ID is `VE-MCB-016` | Correct spelling everywhere |
| Leading failure modes | 1. Contact overheating, 2. Terminal connection, 3. Nuisance tripping; least: Mechanical failure | Matches current CSV & SQLite counts (287, 246, 239, 176, 154, 128) | Compute dynamically |
| Problem batch note | Names `B2411_VE-MCB-032_1` (1× multiplier, high volume) & `B2403_VE-MCB-016_1` (3× multiplier) | Historical EDA observation | Do **not** hardcode; calculate batch metrics live & flag small sample sizes |
| Rejected claim cost | Notes recurring `₹250` charge ("may represent a standard visiting fee") | Confirmed: all 117 rejected claims average `₹250.00` (total `₹29,250.00`) | Report cost neutrally; do **not** assert unverified fee policy |
| Operational metrics | Notes avg/median resolution ~17 days, max 30 days; notes backlog/SLA data absent | Confirmed avg `16.69` days | Do **not** fabricate backlog, pending status, or SLA compliance |

### 2.2 `VoltEdge-Reliability-Analysis.docx` (16 pages)

Verified **strong agreement** with Phase A audit:
- **Unit & failure counts:** 41,390 registered units, 1,230 failures (2.97% raw proportion).
- **Family breakdown:** MCB 31,067 / 822 (2.65%, 24-mo warranty); MCCB 10,323 / 408 (3.95%, 36-mo warranty).
- **Product proportions:** `VE-MCCB-250` (4.69%) highest, `VE-MCB-016` (2.45%) lowest.
- **Failure ages:** Median ranges 312 days (`VE-MCCB-100`) to 445 days (`VE-MCCB-400`); describes *failed units only*.
- **Kaplan–Meier (overall):** Day 90 `99.5772%`, Day 180 `99.1834%`, Day 365 `98.3774%`, Day 540 `97.4953%`, Day 720 **`96.7161%`** (note: Section 12 summary has a minor rounding typo `96.7162%`; Section 6.2 table shows `96.7161%`).
- **Kaplan–Meier median:** `inf` — **must explain** this means survival stayed above 50% during observation, *not* infinite product life.
- **Common 720-day horizon:** 54 failures occur after Day 720 (53 MCCB, 1 MCB) → 1,176 observed failures within 720 days.
- **Weibull shape (`β`) & 95% CI:** MCB `1.0329` (`[0.9637, 1.1020]`, p = `0.3518`), MCCB `0.9401` (`[0.8442, 1.0360]`, p = `0.2211`). Both CIs include `1.0`.
- **AIC comparison (within-family only):**
  - MCB: Exponential `18,153.16` (Δ0.00), Weibull `18,154.28` (Δ1.11–1.12), Log-normal `18,165.43` (Δ12.26).
  - MCCB: Exponential `7,665.33` (Δ0.00), Weibull `7,665.90` (Δ0.56–0.57), Log-normal `7,677.83` (Δ12.49).
- **Important guardrails to preserve in UI:**
  1. Never compare AIC values *across* families (MCB vs MCCB) — only within the same family dataset.
  2. Never present fitted Weibull scale (`η ≈ 20,734–22,166` days) or median survival (`~14,540–15,010` days) as realistic product-life estimates (heavy censoring beyond 720 days).
  3. Exposure validation note: `761` earlier normalized-date mismatches came from stripping timestamps; original-timestamp validation gave **0** mismatches.
  4. Statistical patterns ≠ proven physical failure mechanisms or manufacturing root causes.

### 2.3 Existing Logo (`notebooks/docs/img/VoltEdge Logo.png`)

Inspected directly:
- Contains an **original circuit-breaker silhouette** (DIN-rail MCB/MCCB profile) paired with an orange-red lightning bolt and dark navy sans-serif `VoltEdge` wordmark.
- **No Eaton branding** or visual identity overlap.
- **Recommendation for Phase C:** Preserve the original circuit-breaker silhouette concept as a clean vector `app/assets/logo.svg`, recolored to the platform palette (Navy `#142B45` + Teal `#16B8A6`) with `RELIABILITY INTELLIGENCE` underneath, avoiding the bright orange-red bolt so red (`#DC5454`) stays reserved for critical risk states.

---

## 3. Data Architecture Decision: CSV-First vs SQLite-First

| Criterion | Option A — CSV-first (`data/raw/*.csv`) | Option B — SQLite-first (`data/voltedge.db`) |
|---|---|---|
| Reliability & consistency | Direct single source of truth; avoids stale `.db` rebuild risk | Requires trusting `voltedge.db` stays synced with CSVs |
| Ease of maintenance | Pure Pandas/NumPy; zero SQL schema drift | SQL queries + Python post-processing (two languages) |
| Performance (41,390 rows) | Loads in ~0.3s; instant once cached with `@st.cache_data` | Slightly faster queries, negligible at 41k rows |
| Deployment simplicity | ~5.6 MB total CSVs; works cleanly in Git & Streamlit Cloud | 6.95 MB binary `.db` file; harder to diff/review in Git |
| Testing | Easy to pass synthetic in-memory DataFrames to services | Needs temp SQLite fixtures for unit tests |
| Fit for fixed synthetic data | **Excellent** | Adequate, adds unnecessary binary artifact |

### Decision: **Option A — CSV-first**
Use the six read-only CSVs in `data/raw/` via a configurable relative path (`config/settings.py`). Load once and cache in memory with `@st.cache_data`. Keep `data/voltedge.db` untouched as an analytical reference; optionally cross-check parity against it during QA.

No Supabase, PostgreSQL, REST API, or extra infrastructure is needed for a fixed 41,390-row synthetic dataset.

---

## 4. Final Application Folder Structure

Minor simplification from the prompt proposal: keep `tables.py` lean (only if reused across ≥2 pages) so we don't create dead wrappers.

```text
app/
├── Home.py                         # Entry point, page config, landing Overview or redirect
├── PHASE_B_ARCHITECTURE.md         # This document
├── pages/
│   ├── 01_Executive_Overview.py    # KPIs, product/family/region/warranty summary, insights
│   ├── 02_Product_Reliability.py   # Global filters, exposure rate, failure age, trend, spec card
│   ├── 03_Failure_Quality.py       # Failure modes, FMEA/RPN, batch risk, region & heatmap
│   ├── 04_Warranty_Analytics.py    # Claim KPIs, status, rejections, costs, claim table + CSV
│   ├── 05_Survival_Statistics.py   # Live KM curves + checkpoints, Weibull/Exp/LogN AIC, notes
│   └── 06_8D_Problem_Solving.py    # Interactive D0–D8 workspace, actions, JSON export/import
├── components/
│   ├── branding.py                 # SVG logo, custom CSS loader, footer, synthetic badge
│   ├── sidebar.py                  # Navigation branding, dataset info, data quality expander
│   ├── kpi_cards.py                # Reusable metric cards (INR formatting)
│   ├── filters.py                  # Scoped filter bar + Reset Filters + active summary
│   └── charts.py                   # Shared Plotly layout theme & color palette
├── services/                       # Pure Python — NO Streamlit imports
│   ├── data_loader.py
│   ├── data_validation.py
│   ├── reliability_metrics.py
│   ├── warranty_metrics.py
│   ├── survival_analysis.py
│   └── insight_generator.py
├── assets/
│   ├── logo.svg                    # Original minimal breaker + pulse vector mark
│   └── custom.css                  # Enterprise SaaS styling (#142B45, #1F4565, #16B8A6)
├── config/
│   └── settings.py                 # Paths, cutoff date, horizon, palette, baseline refs
├── tests/
│   ├── test_data_validation.py
│   ├── test_metrics.py
│   └── test_survival.py
├── requirements.txt                # Pinned compatible packages for Streamlit Cloud
├── README.md                       # Architecture, local run steps, deploy guide
└── .gitignore
```

---

## 5. Architecture & Data Flow

```mermaid
flowchart LR
    CSV["data/raw/*.csv (Read-Only)"] --> DL["services/data_loader.py (Cached in UI)"]
    DL --> DV["services/data_validation.py"]
    DL --> RM["services/reliability_metrics.py"]
    DL --> WM["services/warranty_metrics.py"]
    DL --> SA["services/survival_analysis.py"]
    RM --> IG["services/insight_generator.py"]
    WM --> IG
    DV --> UI["components/ + pages/ (Streamlit UI)"]
    RM --> UI
    WM --> UI
    SA --> UI
    IG --> UI
    UI --> EXP["CSV & JSON Exports (Download)"]
```

**Core rule:** `services/` never import `streamlit`. Pages handle only layout, filter state, calling services, rendering Plotly figures/KPI cards, and download buttons.

---

## 6. Service Responsibilities & Interface Contracts

| Service | Responsibility | Inputs | Outputs | Key Calculations / Error Handling | Tests |
|---|---|---|---|---|---|
| `data_loader.py` | Load 6 core CSVs using relative path, parse date columns, strip whitespace, keep `NaN` intact (no silent imputation) | `data_dir: Path \| None` | `dict[str, pd.DataFrame]` (`products`, `failure_modes`, `sales`, `units`, `failures`, `claims`) | Raise clear `FileNotFoundError` / `ValueError` if file missing or unparseable dates; verify columns exist | Missing file, schema keys, date dtypes, row counts |
| `data_validation.py` | Run startup integrity checks without mutating data | `data: dict[str, pd.DataFrame]` | `ValidationReport` (check list, status `PASS`/`WARN`/`FAIL`, summary counts) | PK uniqueness, FK integrity, date order (`ship ≤ install ≤ failure ≤ claim ≤ resolution`), non-negative costs, duplicate rows, missing-value profile (flags `817` expected missing `rejection_reason` as info, not error), baseline comparison | Corrupted PK/FK, negative cost, unexpected null, clean pass on real data |
| `reliability_metrics.py` | Population, failure, exposure, batch, region, and trend metrics | `units`, `failures`, `products`, optional filter dict & `cutoff_date` | Summary dicts + DataFrames (by product, family, region, batch, mode, monthly trend) | Unique `unit_id` counts; raw failure % = `failed / total`; exposure days = `failure - install` (failed) or `min(warranty_end, cutoff) - install` (non-failed); rate per 1,000 unit-years = `1000 * failed / (exp_days / 365.25)`; batch warning flag for small `n` (e.g., `n < 30`); preserve missing `batch_risk_multiplier` as `NaN` (never `0`) | Exact baseline sums, zero-unit division safety, small-batch flag, exposure math |
| `warranty_metrics.py` | Claim volume, approval/rejection rates, costs, resolution days, join-safe table | `claims`, optional `failures`/`units` (left-join on unique `unit_id`) | KPI dict + DataFrames (status, rejections, by product, by mode, trend, claim table) | Unique `claim_id` counts; never duplicate `warranty_cost` via 1-to-many joins; preserve `NaN` rejection reasons on approved claims | Total ₹3,137,770.85, approved ₹3,108,520.85, rejected ₹29,250.00, no double counting |
| `survival_analysis.py` | Interactive Kaplan–Meier fitting & parametric model comparison (`Exponential`, `Weibull`, `Log-normal`) | `units`, `failures`, `cutoff_date`, `horizon_days=720`, `method="python" \| "sql"` | Survival curve DF, milestone DF (days 90/180/365/540/720), parametric AIC/parameter table, risk counts | Right censoring per Section 9; `lifelines` fitters; catch empty/zero-event subsets cleanly and return structured empty result | Python & SQL Day-720 reproduction, censoring counts, 54 post-720 events, AIC ordering |
| `insight_generator.py` | Generate concise, neutral, data-backed bullet statements | Output dicts/DFs from `reliability_metrics` & `warranty_metrics` | `list[str]` | Purely factual templates (highest raw %, highest exposure rate, family gap, approval %, highest cost product/mode); **no** invented root causes | Non-empty strings, correct top product/region, empty-filter fallback |

---

## 7. Analytical Definitions & Methodology Decisions

| Concept | Exact Formula / Rule | Source & Disclosure |
|---|---|---|
| Total registered units | `units["unit_id"].nunique()` | `41,390` baseline |
| Total failed units | `failures["unit_id"].nunique()` | `1,230` baseline (no repeat failures in dataset) |
| Raw failure proportion | `unique failed units / unique registered units × 100` | Descriptive only — **never** label as exposure-adjusted rate |
| Exposure-adjusted failure rate | `1,000 × observed failures / (sum(exposure_days) / 365.25)` | Failed: `install → failure`. Non-failed: `install → min(warranty_end, 2026-12-31)` |
| Warranty claim rate | `unique claimed unit_id / unique failed unit_id × 100` | `934 / 1,230 = 75.93%` |
| Claim approval rate | `approved claims / total claims × 100` | `817 / 934 = 87.47%` |
| Warranty cost | `SUM(warranty_cost)` over unique `claim_id` | INR (`₹3,137,770.85` total) |
| FMEA / RPN | Read directly from `failure_mode_master.csv` (`S × O × D`) | Present as *source reference FMEA assessment*, never as field-proven root cause |
| Weibull interpretation | Report `β`, 95% CI, `η`, and AIC within each family only | Explicitly note CIs include `1.0` and `η` is an out-of-horizon extrapolation |

---

## 8. Filtering & Denominator Rules

**Critical invariant:** Filtering an event-level attribute (`failure_mode`, `claim_status`, `rejection_reason`) **must never shrink the registered-unit denominator**.

| Filter | Applies to `unit_registry` (Denominator)? | Applies to `failure_events`? | Applies to `warranty_claims`? |
|---|---|---|---|
| `Product family` (`MCB` / `MCCB`) | Yes | Yes | Yes |
| `Product` (`VE-MCB-016` .. `VE-MCCB-400`) | Yes | Yes | Yes |
| `Region` (`East`, `North`, `South`, `West`) | Yes | Yes | Yes |
| `Batch ID` | Yes | Yes | Yes |
| `Installation / Shipment date range` | Yes | Yes (matched by `unit_id`) | Yes (matched by `unit_id`) |
| `Failure mode` | **No** (keeps full filtered unit population) | Yes | Yes |
| `Claim status` / `Rejection reason` | **No** (keeps full filtered unit population) | **No** | Yes |

Every KPI card and chart subtitle must display the active filter basis (e.g., `Basis: 31,067 MCB units | Cutoff: 31 Dec 2026`). A **Reset Filters** button clears all controls on the page to default.

---

## 9. Survival Analysis Methodology & Discrepancy Handling

### Primary Methodology (Python / `07_reliability_analysis.py`)
- Normalized calendar dates (`installation_date`, `warranty_end_date`, `failure_date`).
- `observation_end_date = min(warranty_end_date, 2026-12-31)`.
- `event_observed = 1` if `failure_date` exists and `≤ observation_end_date`, else `0`.
- `duration_days = (failure_date if event == 1 else observation_end_date) - installation_date`.
- Common-horizon comparison (for parametric models & family comparison): clip `duration_days` at `720` and censor events occurring after Day `720` (**54 units**: 53 MCCB, 1 MCB).

### Documented Discrepancy vs SQL (`10_sql_reliability_analysis.sql`)

| Checkpoint | Python (Primary) | SQL (Reference) | Difference (SQL − PY) | Reason |
|---|---|---|---|---|
| Day 90 (Overall) | `99.5772%` | `99.5772%` | `0.0000 pp` | Identical risk set |
| Day 180 (Overall) | `99.1834%` | `99.1834%` | `0.0000 pp` | Identical risk set |
| Day 365 (Overall) | `98.3774%` | `98.3774%` | `0.0000 pp` | Identical risk set |
| Day 540 (Overall) | `97.4953%` | `97.4953%` | `0.0000 pp` | Identical risk set |
| **Day 720 (Overall)** | **`96.7161%`** | **`96.7429%`** | **`+0.0268 pp`** | **9,544 MCB units** reach `warranty_end_date` before Day 720 (24-mo warranty from shipment) |
| **Day 720 (MCB)** | **`96.9524%`** | **`96.9865%`** | **`+0.0341 pp`** | Python shrinks MCB risk set (`10,552` total at risk vs `19,855` in SQL) |
| Day 720 (MCCB) | `96.0110%` | `96.0110%` | `0.0000 pp` | 36-mo warranty; 0 units censored early |

The Survival page will render Python as primary and display a transparent, collapsible **SQL vs Python Reconciliation Table** explaining this exact mechanism. Neither result is averaged or hidden.

---

## 10. 8D Problem-Solving Persistence Approach

Streamlit Community Cloud runs on an **ephemeral container filesystem** — any local JSON/SQLite writes are wiped on app sleep, restart, or redeploy.

**Recommended design (zero backend):**
- Store active investigation state in `st.session_state["eight_d_record"]`.
- Pre-populate one **clearly labelled synthetic example template** (e.g., *Candidate Investigation: Contact Overheating — Not a Proven Root Cause*), with all fields editable.
- Provide **Export JSON** (`st.download_button`) and **Import JSON** (`st.file_uploader`) with schema validation on upload.
- Explicitly note in UI: *"Browser session only — export JSON to save your work permanently."*

---

## 11. Dependency & Environment Recommendations

Current `.venv`: **Python 3.12.4**

| Package | Current Version | Status | Recommendation |
|---|---|---|---|
| `pandas` | `2.3.3` | Installed | **Keep** (compatible with Streamlit & Plotly) |
| `numpy` | `2.5.5` | Installed | **Keep** |
| `scipy` | `1.18.1` | Installed | **Keep** |
| `lifelines` | `0.30.3` | Installed | **Keep** |
| `pytest` | `9.2.0` | Installed | **Keep** (dev/test only — omit from cloud `requirements.txt` if desired) |
| `SQLAlchemy` | `2.1.9` | Installed | **Not needed** for CSV-first app |
| `streamlit` | *Not installed* | **Required** | Install compatible `streamlit>=1.40,<2.0` in Phase C |
| `plotly` | *Not installed* | **Required** | Install compatible `plotly>=5.24,<7.0` in Phase C |

**Unnecessary / excluded:** `matplotlib`, `seaborn`, `jupyter*`, `SQLAlchemy`, `openpyxl`, cloud SDKs.  
**No upgrades/downgrades** performed during Phase B. When building `app/requirements.txt` in Phase C, pin exact tested versions verified in `.venv` for reproducible Streamlit Community Cloud builds.

---

## 12. Testing Strategy & Baseline Values

Tests live under `app/tests/` and run completely headlessly via `pytest app/tests` (no Streamlit runtime required):

1. **`test_data_validation.py`:** Real CSVs load cleanly; 6 tables present; PKs unique; FKs valid; date order valid; only expected `817` `rejection_reason` nulls; synthetic malformed DF triggers `FAIL`/`WARN`.
2. **`test_metrics.py`:** Exact baseline assertions:
   - Registered units = `41,390` (MCB `31,067`, MCCB `10,323`)
   - Failed units = `1,230` (MCB `822`, MCCB `408`)
   - Raw failure % = `2.97%` (±`0.01`) overall, `2.65%` MCB, `3.95%` MCCB
   - Exposure rate = `15.70` MCB, `20.57` MCCB failures / 1,000 unit-years (±`0.05`)
   - Claims = `934` (`817` approved / `117` rejected), approval `87.47%` (±`0.01`)
   - Costs = `₹3,108,520.85` approved, `₹29,250.00` rejected, `₹3,137,770.85` total (±`0.01`)
   - Avg resolution = `16.69` days (±`0.05`)
   - Denominator invariance when filtering `failure_mode` or `claim_status`
   - Edge cases: empty filter result, zero denominator, missing `batch_risk_multiplier` preserved as `NaN`
3. **`test_survival.py`:**
   - Python KM checkpoints match `99.5772%`, `99.1834%`, `98.3774%`, `97.4953%`, `96.7161%` (±`0.001 pp`)
   - SQL-mode KM Day-720 reproduces `96.7429%` overall, `96.9865%` MCB, `96.0110%` MCCB (±`0.001 pp`)
   - Post-720 censored events = `54` (`53` MCCB, `1` MCB)
   - Parametric AIC order: `Exponential < Weibull < Log-normal` for both families; Weibull `β` matches `1.0329` (MCB) and `0.9401` (MCCB) (±`0.001`)

---

## 13. Deployment Architecture & Prerequisites

Target: **Streamlit Community Cloud** (free tier).
- Entry point: `app/Home.py`
- Repository layout: root contains `data/raw/` (6 core CSVs only, ~5.6 MB) + `app/`.
- Paths: strictly `Path(__file__).resolve().parents[2] / "data" / "raw"` — **zero** hardcoded Windows paths.
- Secrets / API keys: **none required**.
- Excluded via `.gitignore`: `.venv/`, `__pycache__/`, `*.pyc`, `data/voltedge.db` (optional exclusion), `.DS_Store`, IDE configs.

---

## 14. Risks, Limitations, and Unresolved Decisions

### Risks & Limitations
- **Synthetic dataset:** Generated correlations and injected 3× batch risk (`B2403_VE-MCB-016_1`) do not represent real-world field reliability.
- **High right-censoring (~97%):** Long-term tail extrapolation (`η`, median survival) is statistically weak beyond Day 720.
- **No operational backlog data:** Cannot calculate pending claims, aging buckets, or SLA compliance.
- **Ephemeral cloud storage:** 8D records are lost on session reset unless exported as JSON.
- **Performance on cloud free tier:** Fitting parametric models on 41k rows takes ~1–2s per uncached run; **mitigation:** cache with `@st.cache_data` keyed on filter tuple.
- **Streamlit / NumPy 2.5 compatibility:** `numpy 2.5.5` is very recent; verify exact compatibility when installing `streamlit` and `plotly` in Phase C.

### Unresolved Questions for Approval Before Phase C
1. **Landing page:** Should `app/Home.py` directly render the Executive Overview content (fewer clicks, cleaner URL), or stay a separate welcome page above `01_Executive_Overview.py`? *(Recommendation: render Executive Overview directly in `Home.py` or auto-navigate cleanly.)*
2. **Product label format:** Display `VE-MCB-016` (ID used across SQL/DOCX/EDA) or `MCB-16` (`product_model` column)? *(Recommendation: `VE-MCB-016` in charts/tables, show `product_model` in detail card.)*
3. **Batch `n` warning threshold:** Flag small batches as `n < 30` units by default?
4. **Git deployment scope:** Should `data/raw/` remain in place for Streamlit Cloud (requires keeping the 6 CSVs committed) or copy them into `app/data/`? *(Recommendation: keep `data/raw/` in place via relative path — zero duplication.)*

---

*Phase B complete. No application code, pages, services, or package installations have been executed.*
