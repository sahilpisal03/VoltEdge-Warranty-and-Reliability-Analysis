# VoltEdge — Phase C: Implementation Report

**Status:** Complete — **Dashboard UI pages (Phase D) have NOT been implemented**  
**Date:** 2026-12-31  
**Project Root:** `C:\Users\WELCOME\OneDrive\Desktop\VoltEdge`

---

## 1. Files Created (No Existing Files Modified)

- `app/config/__init__.py`
- `app/config/settings.py` — relative paths (`data/raw/`), cutoff date (`2026-12-31`), 720-day horizon, small-batch threshold (`30`), palette, schema definitions, baseline validation references
- `app/services/__init__.py`
- `app/services/data_loader.py` — read-only CSV loader, whitespace cleaning, safe date parsing (preserves `NaN`/`NaT`)
- `app/services/data_validation.py` — schema, PK/FK, relationship, null (`817` expected missing `rejection_reason` as `INFO`), duplicate, date order, domain, numeric range, and baseline checks
- `app/services/reliability_metrics.py` — unique-unit reliability, exposure-adjusted rate per 1,000 unit-years, denominator-safe filtering, family/product/region/batch/mode/age/trend aggregations
- `app/services/warranty_metrics.py` — deduplicated `claim_id` KPIs, approval/rejection rates, cost breakdowns, rejection reasons, resolution days, product/region/mode/monthly trend
- `app/services/survival_analysis.py` — Python (primary) and SQL (reference) censoring datasets, Lifelines Kaplan–Meier fitting & milestones, Day-720 reconciliation helper, within-family Exponential/Weibull/Log-normal AIC comparison
- `app/services/insight_generator.py` — INR formatter (`format_inr`) and factual, population-qualified rule-based insights (no causal claims)
- `app/tests/__init__.py`
- `app/tests/test_data_validation.py` (7 tests)
- `app/tests/test_metrics.py` (8 tests)
- `app/tests/test_survival.py` (4 tests)
- `app/requirements.txt` — pinned production dependencies only
- `app/README.md`
- `app/.gitignore`
- `app/PHASE_C_IMPLEMENTATION_REPORT.md` — this report

All files under `data/` and `notebooks/` remain **completely untouched** (verified via `LastWriteTime`).

---

## 2. Environment & Dependency Changes

- **Python:** `3.12.4`
- **Existing scientific stack kept intact:** `pandas==2.3.3`, `numpy==2.5.5`, `scipy==1.18.1`, `lifelines==0.30.3`, `pytest==9.2.0`
- **Streamlit:** `1.69.0` was already installed in `.venv` and is compatible with `numpy==2.5.5` and `pandas==2.3.3`.
- **Plotly:** Aligned from `7.3.0` → **`6.9.0`** (`plotly>=5.24,<7.0` pin) to ensure stable compatibility across Streamlit/Plotly Express APIs.
- **No other packages** were upgraded, downgraded, or added.
- `app/requirements.txt` excludes dev/test packages (`pytest`, `jupyter`, `matplotlib`, `seaborn`, `SQLAlchemy`).

---

## 3. Architecture Implemented

- **CSV-first, read-only** from `../data/raw/`.
- **Pure Python services layer:** zero `streamlit` imports anywhere in `app/services/`.
- **Denominator-safe filtering:** `apply_unit_filters(..., failure_modes=...)` filters `failures` only and preserves the registered-unit denominator. `apply_claim_filters(...)` operates strictly on `claims`.
- **Primary product label:** `VE-MCB-016` .. `VE-MCCB-400` (`product_id`), with `product_model` (`MCB-16` .. `MCCB-400`) retained as secondary spec metadata.
- **Small-batch flag:** `is_small_batch` uses configurable threshold `SMALL_BATCH_THRESHOLD = 30` (descriptive warning only). Missing `batch_risk_multiplier` on zero-failure batches is preserved as `NaN` (never coerced to `0`).
- **No fabricated operational metrics:** no pending-claim, backlog, or SLA metrics exist in `warranty_metrics.py`.

---

## 4. Data Validation Results

`validate_datasets(load_all_tables())` result on the real dataset:
- **Status:** `PASS` (`0` FAIL, `0` WARN)
- **Expected missing values:** `817` missing `rejection_reason` on `Approved` claims reported as `INFO` (0 missing on `Rejected` claims).
- All 6 tables, required columns, primary keys, foreign keys, sales-to-unit reconciliation (`41,390 = 41,390`), date order, categorical domains, numeric ranges, and baseline counts passed.

---

## 5. Analytical Baseline Reconciliation

| Metric | Phase A Baseline | Service Output | Status |
|---|---|---|---|
| Registered units | `41,390` | `41,390` | Exact match |
| Unique failed units | `1,230` | `1,230` | Exact match |
| Raw failure proportion | `2.97%` | `2.97%` (MCB `2.65%`, MCCB `3.95%`) | Exact match |
| MCB exposure-adjusted rate | `15.70` / 1,000 unit-yrs | `15.70` (within ±0.05) | Exact match |
| MCCB exposure-adjusted rate | `20.57` / 1,000 unit-yrs | `20.57` (within ±0.05) | Exact match |
| Warranty claims | `934` (`817` / `117`) | `934` (`817` / `117`) | Exact match |
| Approval / rejection rate | `87.47%` / `12.53%` | `87.47%` / `12.53%` | Exact match |
| Total warranty cost | `₹3,137,770.85` | `₹3,137,770.85` (`₹3,108,520.85` + `₹29,250.00`) | Exact match |
| Avg resolution days | `16.69` | `16.69` (within ±0.05) | Exact match |
| KM overall checkpoints | 90d `99.5772%` · 180d `99.1834%` · 365d `98.3774%` · 540d `97.4953%` · 720d `96.7161%` | Exact match (±0.001 pp) | Exact match |
| SQL vs Python KM Day-720 | SQL `96.7429%` (MCB `96.9865%`, MCCB `96.0110%`) vs PY `96.7161%` (MCB `96.9524%`, MCCB `96.0110%`) | Reproduced side-by-side (±0.001 pp) | Reconciled |
| Post-720 censored events | `54` (`53` MCCB, `1` MCB) → `1,176` within 720d | `54` (`53` MCCB, `1` MCB) | Exact match |
| Parametric AIC order (both families) | `Exponential < Weibull < Log-normal` | Exact match; Weibull β `1.0329` (MCB), `0.9401` (MCCB); both 95% CIs include `1.0` | Exact match |

**Discrepancy explanation (preserved, not hidden):** The `0.0268 pp` overall (`0.0341 pp` MCB, `0.0000 pp` MCCB) Day-720 KM difference occurs solely because Python censors non-failed units at `min(warranty_end_date, 2026-12-31)`, censoring 9,544 MCB units (24-month warranty from shipment) slightly before Day 720, whereas SQL ignores `warranty_end_date` and caps follow-up at `min(720, cutoff - install_date)`.

---

## 6. Automated Test Results

Command: `.\.venv\Scripts\python.exe -m pytest app/tests -v`

- **Result:** **`19 passed in 33.86s`** (`0 failed`, `0 skipped`, `0 errors`).
- Suites:
  - `test_data_validation.py`: 7 passed
  - `test_metrics.py`: 8 passed
  - `test_survival.py`: 4 passed

---

## 7. Known Limitations & Items to Note Before Phase D

- **No Streamlit UI pages exist yet** (`app/Home.py`, `app/pages/*`, `app/components/*`, `app/assets/*` are Phase D).
- **Synthetic dataset:** Insights and patterns are portfolio demonstrations only; never state physical failure causation.
- **High right-censoring (~97%):** Keep survival interpretation focused within the 720-day horizon; never present Weibull `η` or median survival as realistic product lifetimes.
- **Runtime:** First uncached test run takes ~34s mostly due to importing `lifelines` and fitting parametric models; in Phase D wrap `load_all_tables()` and survival fits with `@st.cache_data` for fast interactive responsiveness.
- **Cloud compatibility note:** When deploying to Streamlit Community Cloud, confirm `numpy==2.5.5` wheels are supported on the selected cloud Python version (3.12).
