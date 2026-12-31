"""Cached Streamlit data-access boundary wrapping pure Python services."""

import pandas as pd
import streamlit as st

from app.config.settings import ANALYSIS_CUTOFF, COMMON_HORIZON_DAYS
from app.services.data_loader import load_all_tables
from app.services.data_validation import ValidationReport, validate_datasets
from app.services.survival_analysis import (
    build_survival_dataset,
    compare_km_methods_day720,
    fit_kaplan_meier,
    fit_parametric_models,
)


@st.cache_data(show_spinner="Loading VoltEdge synthetic datasets...")
def get_tables() -> dict[str, pd.DataFrame]:
    """Load and cache all six read-only CSV datasets."""
    return load_all_tables()


@st.cache_data(show_spinner=False)
def get_validation_report() -> ValidationReport:
    """Run startup validation once on the cached datasets."""
    return validate_datasets(get_tables())


@st.cache_data(show_spinner="Computing Kaplan-Meier survival curves...")
def get_km_bundle(
    families: tuple[str, ...],
    products: tuple[str, ...],
    regions: tuple[str, ...],
    method: str = "python",
    horizon_days: int = COMMON_HORIZON_DAYS,
) -> dict[str, object]:
    """Compute cached Overall, MCB, and MCCB Kaplan-Meier fits for selected filters."""
    tables = get_tables()
    units = tables["units"]
    failures = tables["failures"]
    if families:
        units = units[units["family"].isin(families)]
    if products:
        units = units[units["product_id"].isin(products)]
    if regions:
        units = units[units["region"].isin(regions)]
    failures = failures[failures["unit_id"].isin(units["unit_id"])]

    surv_df = build_survival_dataset(
        units, failures, cutoff_date=ANALYSIS_CUTOFF, method=method, horizon_days=horizon_days
    )
    results = {"Overall": fit_kaplan_meier(surv_df, label="Overall")}
    for fam in ("MCB", "MCCB"):
        sub = surv_df[surv_df["family"] == fam]
        if not sub.empty:
            results[fam] = fit_kaplan_meier(sub, label=fam)
    return {"surv_df": surv_df, "km": results}


@st.cache_data(show_spinner=False)
def get_km_reconciliation() -> pd.DataFrame:
    """Cached Day-720 Python vs SQL Kaplan-Meier reconciliation table."""
    tables = get_tables()
    return compare_km_methods_day720(
        tables["units"], tables["failures"], cutoff_date=ANALYSIS_CUTOFF, horizon_days=COMMON_HORIZON_DAYS
    )


@st.cache_data(show_spinner="Fitting parametric distributions...")
def get_parametric_bundle() -> dict[str, pd.DataFrame]:
    """Cached within-family Exponential, Weibull, and Log-normal model fits."""
    tables = get_tables()
    surv_df = build_survival_dataset(tables["units"], tables["failures"], cutoff_date=ANALYSIS_CUTOFF, method="python")
    return {
        "MCB": fit_parametric_models(surv_df[surv_df["family"] == "MCB"], group_label="MCB"),
        "MCCB": fit_parametric_models(surv_df[surv_df["family"] == "MCCB"], group_label="MCCB"),
    }
