# VoltEdge — Implementation History (Phases B–F Summary)

This document consolidates the five engineering phase reports originally stored in `app/`. The full, unmodified original reports are preserved under [`docs/archive/phase-reports/`](./archive/phase-reports/).

> **Dataset disclaimer:** All metrics and analyses use a **synthetic portfolio dataset** (`41,390` registered units, `1,230` recorded failures, `934` warranty claims). This is not an Eaton product or real field operational data.

---

## Phase Overview

| Phase | Scope | Outcome | Original Report |
|---|---|---|---|
| **Phase B** | Architecture & Environment Design | Inspected both EDA/Reliability docs and existing logo; selected CSV-first read-only architecture, pure Python services, Python/Lifelines primary KM methodology, denominator-safe filtering, and session-state + JSON 8D persistence. | [PHASE_B_ARCHITECTURE.md](./archive/phase-reports/PHASE_B_ARCHITECTURE.md) |
| **Phase C** | Environment Setup & Core Services | Kept `.venv` scientific stack intact (`pandas 2.3.3`, `numpy 2.5.5`, `scipy 1.18.1`, `lifelines 0.30.3`), aligned `plotly` to `6.9.0`, built 6 Streamlit-free service modules + `config/settings.py`, reconciled all Phase A baselines, **19/19 tests passed**. | [PHASE_C_IMPLEMENTATION_REPORT.md](./archive/phase-reports/PHASE_C_IMPLEMENTATION_REPORT.md) |
| **Phase D** | Branding, UI Components & 6 Pages | Created original SVG breaker/pulse logo, theme CSS, shared components (`data_access`, `branding`, `sidebar`, `kpi_cards`, `filters`, `charts`, `tables`), all 6 interactive pages, and `AppTest` smoke tests (**25/25 passed**). | [PHASE_D_IMPLEMENTATION_REPORT.md](./archive/phase-reports/PHASE_D_IMPLEMENTATION_REPORT.md) |
| **Phase E** | Deployment Readiness & Validation | Audited code for hardcoded paths/unsafe calls (0 found), verified FMEA `S×O×D=RPN` math (`All RPN exact: True`), verified Python 3.12 + `pip check` compatibility, added root `requirements.txt` & hardened `.gitignore`, hardened 8D JSON import (1 MB limit, full schema/type validation, explicit apply confirmation), benchmarked cold path (`2.32s`), **25/25 passed**. | [PHASE_E_DEPLOYMENT_READINESS_REPORT.md](./archive/phase-reports/PHASE_E_DEPLOYMENT_READINESS_REPORT.md) |
| **Phase F** | UI/UX Refinement & Theme Compatibility | Added centralized `LIGHT_TOKENS` / `DARK_TOKENS` (`app/components/theme.py`), `.streamlit/config.toml`, live Light/Dark sidebar switcher, theme-aware inline SVG logo, non-overlapping Plotly legends below x-axis (`cliponaxis=False`), equal-height responsive CSS Grid KPI cards preventing INR wrapping, **31/31 tests passed** (all 6 pages × Light & Dark). | [PHASE_F_UI_UX_REFINEMENT_REPORT.md](./archive/phase-reports/PHASE_F_UI_UX_REFINEMENT_REPORT.md) |

---

## Key Architectural Decisions Preserved

1. **CSV-first, read-only:** Core tables load from `data/raw/` via relative paths (no hardcoded machine paths, no external DB or API, zero Streamlit imports in `app/services/`).
2. **Denominator-safe filtering:** Filtering `failure_mode` or `claim_status` never shrinks the registered-unit denominator (`41,390`).
3. **Product labeling & batch flags:** Primary label is `product_id` (`VE-MCB-016` .. `VE-MCCB-400`), secondary is `product_model` (`MCB-16` .. `MCCB-400`). Batches with `< 30` units show a configurable descriptive small-sample warning; missing `batch_risk_multiplier` is preserved as `NaN`.
4. **Survival analysis reconciliation:**
   - **Python primary (`07_reliability_analysis.py` / `lifelines`):** censors non-failed units at `min(warranty_end_date, 2026-12-31)` → Day-720 overall **`96.7161%`** (MCB `96.9524%`, MCCB `96.0110%`).
   - **SQL reference (`10_sql_reliability_analysis.sql`):** caps at `min(720, cutoff − install_date)` without warranty-end censoring → Day-720 overall **`96.7429%`** (MCB `96.9865%`, MCCB `96.0110%`).
   - The `0.0268 pp` difference occurs because `9,544` MCB units reach their 24-month warranty end slightly before Day 720. Both are reported transparently.
5. **Parametric guardrails:** AIC is compared **only within each family** (`Exponential < Weibull < Log-normal`; ΔAIC `< 2` between Exponential and Weibull). Both Weibull shape (`β`) 95% CIs include `1.0` (MCB `1.0329`, MCCB `0.9401`), so there is insufficient evidence of increasing or decreasing hazard. Heavy right-censoring (~97%) limits extrapolation beyond Day 720.
6. **FMEA & 8D integrity:** Source FMEA ratings (`failure_mode_master.csv`) are fictional reference values, not proven field root causes. 8D records live in session state only and use validated JSON export/import (`1 MB` max, explicit confirmation before overwriting).

---

## Verified Baseline Figures

| Metric | Value |
|---|---|
| Registered units | `41,390` (MCB `31,067`, MCCB `10,323`) |
| Unique failed units | `1,230` (`2.97%` raw proportion) |
| Exposure-adjusted failure rate | MCB `15.70` / MCCB `20.57` per `1,000` unit-years |
| Warranty claims | `934` (`817` approved `87.47%` / `117` rejected `12.53%`) |
| Total warranty cost | `₹3,137,770.85` (Approved `₹3,108,520.85` + Rejected `₹29,250.00`) |
| Average resolution time | `16.69` days |
| Post-720 censored failures | `54` (`53` MCCB, `1` MCB) |

---

## Environment & Test Verification

- **Runtime:** Python `3.12` (`.venv` Python `3.12.4`)
- **Production dependencies (`requirements.txt`):** `streamlit==1.69.0`, `plotly==6.9.0`, `pandas==2.3.3`, `numpy==2.5.5`, `scipy==1.18.1`, `lifelines==0.30.3` (`pip check`: no broken requirements).
- **Cold-start benchmark:** `load=1.19s | validate=0.43s | survival+KM=0.70s | total=2.32s` (cached via `@st.cache_data` afterwards).
- **Latest automated test run (Phase F):** `31 passed in 89.17s` (`test_data_validation.py`: 7, `test_metrics.py`: 8, `test_survival.py`: 4, `test_ui_smoke.py`: 12 across Light & Dark themes).

---

## Notable Documentation Conflicts Caught in Phase B

- Earlier `VoltEdge-EDA-Findings` reported an approximate `80/20` claim approval split and `~0.7%` West region rate plus a typo `VE-MCG-016`. The live app computes everything directly from `data/raw/*.csv` (`87.47% / 12.53%`, `VE-MCB-016`) and never reuses stale prose figures.
- Pending-claim, backlog aging, and SLA compliance metrics are intentionally excluded because the source CSVs do not contain those fields.
