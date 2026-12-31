# VoltEdge — Reliability Intelligence Platform

Interactive Warranty & Reliability Analytics platform built with Python, Streamlit, Plotly, and Lifelines on a **synthetic portfolio dataset** (not actual Eaton or third-party operational data).

## Status
- **Phase A (Audit):** Complete
- **Phase B (Architecture):** Complete ([PHASE_B_ARCHITECTURE.md](PHASE_B_ARCHITECTURE.md))
- **Phase C (Core Services & Tests):** Complete ([PHASE_C_IMPLEMENTATION_REPORT.md](PHASE_C_IMPLEMENTATION_REPORT.md))
- **Phase D (Branding, UI Components & 6 Pages):** Complete ([PHASE_D_IMPLEMENTATION_REPORT.md](PHASE_D_IMPLEMENTATION_REPORT.md))
- **Phase E (Deployment Readiness):** Complete ([PHASE_E_DEPLOYMENT_READINESS_REPORT.md](PHASE_E_DEPLOYMENT_READINESS_REPORT.md)) — *not yet deployed publicly*

## Project Structure
```text
VoltEdge/
├── requirements.txt                 # Production deps (Streamlit Cloud standard location)
├── .gitignore                       # Excludes .venv/, caches, secrets; keeps data/raw/*.csv
├── data/raw/                        # Read-only synthetic CSV datasets (6 core tables)
└── app/
    ├── Home.py                      # Entry point & Page 1: Executive Overview
    ├── pages/
    │   ├── 02_Product_Reliability.py
    │   ├── 03_Failure_Quality.py
    │   ├── 04_Warranty_Analytics.py
    │   ├── 05_Survival_Statistics.py
    │   └── 06_8D_Problem_Solving.py
    ├── components/                  # branding, sidebar, kpi_cards, filters, charts, tables, data_access
    ├── services/                    # Pure Python analytics (zero Streamlit imports)
    ├── config/settings.py
    ├── assets/                      # logo.svg, custom.css
    ├── tests/                       # 25 pytest checks (validation, metrics, survival, UI smoke)
    └── requirements.txt             # Mirrors root requirements.txt
```

## Application Pages
1. **Executive Overview (`app/Home.py`):** Headline KPIs, MCB vs MCCB exposure-adjusted rate, product/region/mode/cost charts, dynamic insights.
2. **Product Reliability:** Exposure-adjusted failure rates, failure-age distribution, product spec card, configurable small-batch warning (`n < 30`).
3. **Failure & Quality:** Denominator-safe failure-mode filter, Product × Failure Mode heatmap, regional family comparison, source CSV FMEA reference ratings (explicitly fictional).
4. **Warranty Analytics:** Claim counts, approval/rejection rates, INR cost breakdown, rejection reasons, resolution days, claim-level table + CSV export.
5. **Survival & Statistics:** Cached live Kaplan–Meier curves & checkpoints, SQL vs Python Day-720 reconciliation, within-family parametric AIC comparison.
6. **8D Problem Solving:** Interactive D0–D8 workspace, action tracker, validated JSON export/import (1 MB max, explicit apply confirmation).

## Run Locally (Windows PowerShell)
From the `VoltEdge` project root:
```powershell
.\.venv\Scripts\streamlit.exe run app/Home.py
```

## Run Tests
```powershell
.\.venv\Scripts\python.exe -m pytest app/tests -v
```

## Dependencies
Pinned in both root `requirements.txt` and `app/requirements.txt`:
`streamlit==1.69.0`, `plotly==6.9.0`, `pandas==2.3.3`, `numpy==2.5.5`, `scipy==1.18.1`, `lifelines==0.30.3`.

## Streamlit Community Cloud Deployment Steps
1. Verify `.gitignore` keeps `data/raw/*.csv`, `app/`, and root `requirements.txt` tracked (and excludes `.venv/`, caches, secrets).
2. Commit and push to a **public GitHub repository** (synthetic, non-sensitive portfolio data only).
3. Open [share.streamlit.io](https://share.streamlit.io/) and click **New app**.
4. Select your repository and branch.
5. Set **Main file path** to `app/Home.py`.
6. Under **Advanced settings**, select **Python 3.12**.
7. Click **Deploy** and verify all six pages load cleanly.

## Disclosures & Limitations
- **Synthetic dataset:** All 41,390 units, 1,230 failures, and 934 claims are simulated for portfolio demonstration. Do not treat statistical patterns or FMEA reference ratings as proven field root causes.
- **8D persistence:** Records live in browser `st.session_state` only. Streamlit Community Cloud uses an ephemeral filesystem — always export 8D investigations to JSON to save them permanently.
