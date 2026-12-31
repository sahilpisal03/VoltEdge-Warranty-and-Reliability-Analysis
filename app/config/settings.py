"""Application-wide configuration constants for VoltEdge."""

from pathlib import Path

import pandas as pd

# Project root is VoltEdge/ (two levels above app/config/settings.py).
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "raw"

ANALYSIS_CUTOFF = pd.Timestamp("2026-12-31").normalize()
COMMON_HORIZON_DAYS = 720
SURVIVAL_MILESTONES = (90, 180, 365, 540, 720)
SMALL_BATCH_THRESHOLD = 30
DAYS_PER_YEAR = 365.25

DATA_FILES: dict[str, str] = {
    "products": "product_master.csv",
    "failure_modes": "failure_mode_master.csv",
    "sales": "sales_transactions.csv",
    "units": "unit_registry.csv",
    "failures": "failure_events.csv",
    "claims": "warranty_claims.csv",
}

DATE_COLUMNS: dict[str, tuple[str, ...]] = {
    "products": (),
    "failure_modes": (),
    "sales": ("shipment_date",),
    "units": ("shipment_date", "warranty_end_date", "installation_date"),
    "failures": ("shipment_date", "installation_date", "warranty_end_date", "failure_date"),
    "claims": ("shipment_date", "installation_date", "failure_date", "claim_date", "resolution_date"),
}

REQUIRED_COLUMNS: dict[str, tuple[str, ...]] = {
    "products": (
        "product_id",
        "product_model",
        "product_family",
        "rated_current_A",
        "rated_voltage_V",
        "breaking_capacity_kA",
        "warranty_months",
    ),
    "failure_modes": (
        "failure_mode_id",
        "failure_mode",
        "component",
        "failure_effect",
        "potential_cause",
        "severity",
        "occurrence",
        "detection",
        "RPN",
        "RPN_Rank",
    ),
    "sales": (
        "sale_id",
        "product_id",
        "model",
        "family",
        "region",
        "batch_id",
        "shipment_date",
        "quantity_sold",
    ),
    "units": (
        "unit_id",
        "sale_id",
        "product_id",
        "model",
        "family",
        "region",
        "batch_id",
        "shipment_date",
        "warranty_months",
        "warranty_end_date",
        "installation_date",
    ),
    "failures": (
        "unit_id",
        "sale_id",
        "product_id",
        "model",
        "family",
        "region",
        "batch_id",
        "shipment_date",
        "installation_date",
        "warranty_end_date",
        "failure_date",
        "failure_mode",
        "exposure_days",
        "batch_risk_multiplier",
        "failure_age_days",
    ),
    "claims": (
        "claim_id",
        "unit_id",
        "sale_id",
        "product_id",
        "model",
        "family",
        "region",
        "batch_id",
        "shipment_date",
        "installation_date",
        "failure_date",
        "claim_date",
        "failure_mode",
        "claim_status",
        "rejection_reason",
        "resolution_date",
        "resolution_days",
        "warranty_cost",
    ),
}

VALID_FAMILIES = ("MCB", "MCCB")
VALID_REGIONS = ("East", "North", "South", "West")
VALID_CLAIM_STATUSES = ("Approved", "Rejected")

# Reference baseline values from Phase A audit (used for validation checks, never hardcoded into KPIs).
BASELINE_COUNTS = {
    "products": 6,
    "failure_modes": 6,
    "units": 41390,
    "failures": 1230,
    "claims": 934,
    "approved_claims": 817,
    "rejected_claims": 117,
    "total_warranty_cost": 3137770.85,
}

# Brand & chart palette (MCB=Blue, MCCB=Teal).
PALETTE = {
    "primary": "#142B45",
    "secondary": "#1F4565",
    "accent": "#16B8A6",
    "bg": "#F4F6F9",
    "card": "#FFFFFF",
    "text": "#172B3A",
    "muted": "#64748B",
    "positive": "#16A34A",
    "warning": "#E9A23B",
    "critical": "#DC5454",
    "mcb": "#1F4565",
    "mccb": "#16B8A6",
}

# Documented SQL vs Python Day-720 KM reference (10_sql_reliability_analysis.sql).
SQL_KM_REFERENCE_720 = {
    "Overall": 96.7429,
    "MCB": 96.9865,
    "MCCB": 96.0110,
}
