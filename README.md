![Voltage Logo](./app/assets/logo.svg)

# VoltEdge — Reliability Intelligence Platform

A synthetic-data reliability analytics and quality-engineering portfolio project built to explore product reliability, failure patterns, warranty performance, survival analysis, and structured 8D problem-solving.

> **Data and scope disclaimer:** VoltEdge is an independent portfolio project using a synthetic training dataset. It is not an Eaton product, an Eaton-sponsored project, or an analysis of actual Eaton/customer data. All reported figures describe the synthetic dataset only. They must not be interpreted as real-world product performance, safety findings, or verified physical causes.

## Live dashboard and project overview

- **Dashboard overview:** ![Dashboard Overview](./docs/dashboard-overview.jpg)
- **Live dashboard:** [[Dashboard Link](https://voltedge-reliability-dashboard.streamlit.app/)]
- **Source repository:** [[Github Link](https://github.com/sahilpisal03/VoltEdge-Warranty-and-Reliability-Analysis/tree/main)]

The dashboard is built with Streamlit and provides interactive views across the synthetic reliability dataset. The overview image is intended as a quick visual snapshot of the dashboard; the live application should be used for interactive filtering and exploration.

## Project objectives

VoltEdge was developed to demonstrate an end-to-end reliability analytics workflow:

1. Structure and validate operational-style product, sales, failure, and warranty data.
2. Measure product and product-family reliability using appropriate denominators and exposure.
3. Explore failure modes, quality patterns, and warranty outcomes.
4. Apply survival-analysis methods while making censoring assumptions and limitations explicit.
5. Present decision-support insights through an interactive dashboard.
6. Demonstrate a structured 8D problem-solving workflow without presenting unverified hypotheses as established root causes.

## Dashboard modules

The Streamlit application contains six main pages:

| Page                  | Purpose                                                                                                                  |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Executive Overview    | Summarises the dataset and key reliability, failure, and warranty indicators                                             |
| Product Reliability   | Compares product and family performance, exposure-adjusted rates, failure age, trends, and batches                       |
| Failure & Quality     | Explores failure-mode distribution, product/mode patterns, regional comparisons, and illustrative FMEA reference ratings |
| Warranty Analytics    | Reviews claim outcomes, warranty cost, rejection reasons, and resolution time                                            |
| Survival & Statistics | Presents Kaplan–Meier survival analysis, checkpoints, confidence intervals, and within-family distribution comparisons   |
| 8D Problem Solving    | Provides a D0–D8 problem-solving workspace with notes and JSON import/export                                             |

The interface supports Light and Dark appearance modes.

## Dataset

The project uses six synthetic source CSV files:

1. `product_master.csv`
2. `failure_mode_master.csv`
3. `sales_transactions.csv`
4. `unit_registry.csv`
5. `failure_events.csv`
6. `warranty_claims.csv`

### Dataset snapshot

| Measure                                 | Synthetic dataset value |
| --------------------------------------- | ----------------------: |
| Registered units                        |                  41,390 |
| Recorded failures / unique failed units |                   1,230 |
| Warranty claims                         |                     934 |
| Approved claims                         |                     817 |
| Rejected claims                         |                     117 |
| Total warranty cost                     |           ₹3,137,770.85 |
| Average claim resolution time           |              16.69 days |
| Recorded contact-overheating failures   |                     287 |
| Product models                          |                       6 |
| Batches                                 |                     346 |

These figures are descriptive of the generated dataset and are not actual field or manufacturing results.

### Product coverage

- VE-MCB-016
- VE-MCB-032
- VE-MCB-063
- VE-MCCB-100
- VE-MCCB-250
- VE-MCCB-400

The primary product identifier is displayed as the product label (for example, `VE-MCB-016`); the corresponding model label (for example, `MCB-16`) is secondary information.

## Analytical approach and important definitions

### Reliability metrics

- **Raw failure proportion:** unique failed units divided by registered units. This is not an exposure-adjusted rate.
- **Exposure-adjusted failure rate:** failures divided by accumulated unit-years of exposure. Failed units contribute exposure from installation to failure; non-failed units contribute exposure up to the earlier of warranty expiry or the analysis cutoff.
- Comparisons should account for population size and exposure. Raw counts alone should not be used to infer that one product or batch is less reliable than another.

### Survival analysis

- Kaplan–Meier analysis uses a common 720-day horizon and right-censoring.
- The Python implementation using Lifelines is the primary method. Non-failed units are censored at the earlier of warranty end or the analysis cutoff.
- The SQL implementation uses a different censoring convention: it caps follow-up at the 720-day horizon and analysis cutoff but does not apply warranty-end censoring. Small differences between Python and SQL survival estimates are therefore methodological, not necessarily calculation defects.
- AIC comparisons are made within each product family, not across MCB and MCCB families.
- Heavy censoring limits the strength of long-term extrapolation. Fitted distribution parameters should not be presented as validated real-world product-life estimates.
- Weibull shape confidence intervals in the analysis include 1.0 for both families; the results do not establish a statistically clear increasing or decreasing hazard.

### Failure modes and FMEA

The dashboard includes FMEA reference ratings from the synthetic training data. These ratings are illustrative and are not a validated engineering risk assessment or evidence of physical root cause. RPN is calculated as Severity × Occurrence × Detection.

### 8D problem-solving

The 8D workspace is intended to support structured investigation and documentation. It does not automatically establish root causes. The separate contact-overheating case study is a learning scenario: the torque-related cause and the supplier/batch examples discussed in that exercise are hypotheses or hypothetical examples, not verified findings from the dataset.

## Technology stack

- **Language:** Python
- **Application:** Streamlit
- **Data processing:** pandas, NumPy
- **Scientific/statistical analysis:** SciPy
- **Survival analysis:** Lifelines
- **Visualisation:** Plotly
- **Testing:** pytest and Streamlit AppTest
- **Data storage for the dashboard:** CSV-first local project data
- **Deployment:** Streamlit Community Cloud

Dependency versions are pinned in the repository's `requirements.txt` files. Refer to those files for the authoritative environment specification.

## Repository structure

The following is a high-level guide. Check the current repository for the exact file tree.

```text
VoltEdge/
├── .streamlit/
│   └── config.toml           # Default Streamlit theme configuration
├── data/
│   ├── raw/                  # Synthetic source CSV files (read-only)
│   └── voltedge.db           # Reference SQLite database
├── docs/
│   ├── dashboard-overview.jpg
│   ├── eda-findings.md
│   ├── reliability-analysis.md
│   ├── 8d-contact-overheating-case-study.md
│   ├── implementation-history.md
│   └── archive/phase-reports/ # Original Phase B–F markdown reports
├── notebooks/
│   ├── sql/                  # SQL exploration and reliability analysis
│   ├── outputs/plots/        # Generated exploratory & reliability figures
│   ├── archive/              # Archived scratch scripts
│   └── ...                   # Python data-generation & analysis scripts
├── app/
│   ├── Home.py               # Streamlit entry point / Executive Overview
│   ├── pages/                # Dashboard pages (02–06)
│   ├── components/           # Shared UI, charts, filters, themes, data access
│   ├── services/             # Data loading, validation, and analytical services
│   ├── config/               # Application settings
│   ├── assets/               # Logo and styling assets
│   └── tests/                # Automated tests
├── requirements.txt          # Deployment/root dependencies
└── README.md
```

## Run locally

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd VoltEdge
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use the Python executable inside `.venv` directly or follow your organisation's execution-policy guidance.

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Launch the dashboard

```powershell
streamlit run app/Home.py
```

Open the local URL printed by Streamlit in your browser.

## Run tests

From the repository root, run:

```powershell
pytest app/tests -v
```

The completed Phase F validation reported **31 passing tests**, covering service/baseline checks and all six dashboard pages rendered in both Light and Dark themes. Run the tests again after making changes; the historical result does not guarantee that a later revision passes.

## Data handling and project limitations

- The dataset is synthetic and should be treated as a training/portfolio dataset.
- Do not use the dashboard outputs to make real product-safety, warranty, supplier, or manufacturing decisions.
- A recorded association is not proof of causation.
- Failure counts, warranty claims, and survival estimates depend on the definitions and data-generation assumptions used.
- The 8D workspace stores working state in the active Streamlit session. Export the JSON if the session work needs to be retained; session state should not be treated as permanent storage.
- The dashboard is a portfolio demonstration, not a validated production reliability-management system.
- The project does not claim that its statistical models have been validated against real-world product populations.

## Project documentation

Keep detailed implementation and phase reports in the repository if they are useful for engineering traceability. The root README should remain the concise entry point for visitors.

Available project documentation:

- [Dashboard Overview](./docs/dashboard-overview.jpg)
- [Implementation History (Phases B–F Summary)](./docs/implementation-history.md)
- [EDA Findings](./docs/eda-findings.md)
- [Reliability Analysis](./docs/reliability-analysis.md)
- [8D Contact Overheating Case Study](./docs/8d-contact-overheating-case-study.md)
- [Archived Original Phase Reports](./docs/archive/phase-reports/)

## Acknowledgements

VoltEdge is a self-directed learning and portfolio project focused on reliability engineering, data analytics, statistical reasoning, and product-oriented dashboard development.

---

**Maintainer:** [Sahil Pisal](https://github.com/sahilpisal03)  
**Last updated:** 01 January 2027
