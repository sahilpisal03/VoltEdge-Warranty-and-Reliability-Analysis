"""Reliability, exposure-adjusted failure rate, batch, region, and trend calculations."""

from collections.abc import Iterable

import numpy as np
import pandas as pd

from app.config.settings import ANALYSIS_CUTOFF, DAYS_PER_YEAR, SMALL_BATCH_THRESHOLD


def _safe_pct(numerator: float, denominator: float) -> float:
    return float((numerator / denominator) * 100.0) if denominator > 0 else np.nan


def _safe_rate_per_1000_uy(failures: float, exposure_days: float) -> float:
    unit_years = exposure_days / DAYS_PER_YEAR
    return float((1000.0 * failures) / unit_years) if unit_years > 0 else np.nan


def build_unit_exposure_table(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    cutoff_date: pd.Timestamp = ANALYSIS_CUTOFF,
) -> pd.DataFrame:
    """Build one-row-per-unit exposure table using normalized calendar dates.

    Exposure definition:
    - Failed unit (failure_date <= min(warranty_end_date, cutoff_date)):
      installation_date -> failure_date.
    - Non-failed unit (right-censored):
      installation_date -> min(warranty_end_date, cutoff_date).
    """
    cutoff = pd.Timestamp(cutoff_date).normalize()
    u = units.copy()
    u["installation_date"] = pd.to_datetime(u["installation_date"], errors="coerce").dt.normalize()
    u["warranty_end_date"] = pd.to_datetime(u["warranty_end_date"], errors="coerce").dt.normalize()

    if failures.empty:
        merged = u.copy()
        merged["failure_date"] = pd.NaT
        merged["failure_mode"] = np.nan
        merged["failure_age_days"] = np.nan
        merged["batch_risk_multiplier"] = np.nan
    else:
        f = failures[["unit_id", "failure_date", "failure_mode", "failure_age_days", "batch_risk_multiplier"]].copy()
        f["failure_date"] = pd.to_datetime(f["failure_date"], errors="coerce").dt.normalize()
        # Keep earliest record per unit if duplicates ever appear in an external fixture.
        f = f.sort_values("failure_date").drop_duplicates(subset=["unit_id"], keep="first")
        merged = u.merge(f, on="unit_id", how="left", validate="one_to_one")

    merged["observation_end_date"] = merged["warranty_end_date"].where(merged["warranty_end_date"] < cutoff, cutoff)
    merged["event_observed"] = (
        merged["failure_date"].notna() & (merged["failure_date"] <= merged["observation_end_date"])
    ).astype(int)
    end_date = merged["observation_end_date"].where(merged["event_observed"] == 0, merged["failure_date"])
    merged["exposure_days"] = (end_date - merged["installation_date"]).dt.days.clip(lower=0)
    return merged


def apply_unit_filters(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    *,
    families: Iterable[str] | None = None,
    products: Iterable[str] | None = None,
    regions: Iterable[str] | None = None,
    batches: Iterable[str] | None = None,
    install_date_range: tuple[pd.Timestamp, pd.Timestamp] | None = None,
    shipment_date_range: tuple[pd.Timestamp, pd.Timestamp] | None = None,
    failure_modes: Iterable[str] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Filter units and failures while keeping registered-unit denominators safe.

    IMPORTANT: ``failure_modes`` filters ``failures`` ONLY and never shrinks
    the registered-unit population returned in ``filtered_units``.
    """
    u = units.copy()
    if families is not None:
        u = u[u["family"].isin(list(families))]
    if products is not None:
        u = u[u["product_id"].isin(list(products))]
    if regions is not None:
        u = u[u["region"].isin(list(regions))]
    if batches is not None:
        u = u[u["batch_id"].isin(list(batches))]
    if install_date_range is not None:
        start, end = pd.Timestamp(install_date_range[0]).normalize(), pd.Timestamp(install_date_range[1]).normalize()
        u = u[u["installation_date"].dt.normalize().between(start, end)]
    if shipment_date_range is not None:
        start, end = pd.Timestamp(shipment_date_range[0]).normalize(), pd.Timestamp(shipment_date_range[1]).normalize()
        u = u[u["shipment_date"].dt.normalize().between(start, end)]

    f = failures[failures["unit_id"].isin(u["unit_id"])].copy()
    if failure_modes is not None:
        f = f[f["failure_mode"].isin(list(failure_modes))]

    return u, f


def summarize_reliability(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    cutoff_date: pd.Timestamp = ANALYSIS_CUTOFF,
) -> dict[str, float | int]:
    """Compute headline reliability KPIs using unique units and exposure-adjusted rate."""
    total_units = int(units["unit_id"].nunique())
    failed_units = int(failures["unit_id"].nunique()) if not failures.empty else 0
    if total_units == 0:
        return {
            "total_units": 0,
            "failed_units": 0,
            "raw_failure_pct": np.nan,
            "exposure_unit_years": 0.0,
            "failures_per_1000_unit_years": np.nan,
            "avg_failure_age_days": np.nan,
            "median_failure_age_days": np.nan,
        }

    exp_df = build_unit_exposure_table(units, failures, cutoff_date=cutoff_date)
    exp_days = float(exp_df["exposure_days"].sum())
    observed_fails = int(exp_df["event_observed"].sum())
    ages = failures["failure_age_days"].dropna() if not failures.empty else pd.Series(dtype=float)

    return {
        "total_units": total_units,
        "failed_units": failed_units,
        "raw_failure_pct": _safe_pct(failed_units, total_units),
        "exposure_unit_years": exp_days / DAYS_PER_YEAR,
        "failures_per_1000_unit_years": _safe_rate_per_1000_uy(observed_fails, exp_days),
        "avg_failure_age_days": float(ages.mean()) if not ages.empty else np.nan,
        "median_failure_age_days": float(ages.median()) if not ages.empty else np.nan,
    }


def _grouped_reliability(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    group_cols: list[str],
    cutoff_date: pd.Timestamp = ANALYSIS_CUTOFF,
) -> pd.DataFrame:
    if units.empty:
        return pd.DataFrame(
            columns=group_cols
            + [
                "total_units",
                "failed_units",
                "raw_failure_pct",
                "exposure_days",
                "exposure_unit_years",
                "failures_per_1000_unit_years",
            ]
        )

    exp_df = build_unit_exposure_table(units, failures, cutoff_date=cutoff_date)
    grouped = (
        exp_df.groupby(group_cols, as_index=False)
        .agg(
            total_units=("unit_id", "nunique"),
            failed_units=("event_observed", "sum"),
            exposure_days=("exposure_days", "sum"),
        )
    )
    grouped["exposure_unit_years"] = grouped["exposure_days"] / DAYS_PER_YEAR
    grouped["raw_failure_pct"] = np.where(
        grouped["total_units"] > 0, (grouped["failed_units"] / grouped["total_units"]) * 100.0, np.nan
    )
    grouped["failures_per_1000_unit_years"] = np.where(
        grouped["exposure_unit_years"] > 0,
        (1000.0 * grouped["failed_units"]) / grouped["exposure_unit_years"],
        np.nan,
    )
    return grouped


def reliability_by_product(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    products: pd.DataFrame | None = None,
    cutoff_date: pd.Timestamp = ANALYSIS_CUTOFF,
) -> pd.DataFrame:
    """Product-level reliability summary, optionally enriched with product_master specs."""
    df = _grouped_reliability(units, failures, ["product_id", "model", "family"], cutoff_date=cutoff_date)
    if products is not None and not df.empty:
        spec_cols = [
            "product_id",
            "product_model",
            "rated_current_A",
            "rated_voltage_V",
            "breaking_capacity_kA",
            "warranty_months",
        ]
        avail = [c for c in spec_cols if c in products.columns]
        df = df.merge(products[avail], on="product_id", how="left")
    return df.sort_values("raw_failure_pct", ascending=False).reset_index(drop=True)


def reliability_by_family(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    cutoff_date: pd.Timestamp = ANALYSIS_CUTOFF,
) -> pd.DataFrame:
    """Family-level (MCB vs MCCB) reliability summary."""
    return (
        _grouped_reliability(units, failures, ["family"], cutoff_date=cutoff_date)
        .sort_values("raw_failure_pct", ascending=False)
        .reset_index(drop=True)
    )


def reliability_by_region(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    cutoff_date: pd.Timestamp = ANALYSIS_CUTOFF,
) -> pd.DataFrame:
    """Region-level reliability summary."""
    return (
        _grouped_reliability(units, failures, ["region"], cutoff_date=cutoff_date)
        .sort_values("raw_failure_pct", ascending=False)
        .reset_index(drop=True)
    )


def reliability_by_region_family(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    cutoff_date: pd.Timestamp = ANALYSIS_CUTOFF,
) -> pd.DataFrame:
    """Region × product-family reliability summary."""
    return (
        _grouped_reliability(units, failures, ["region", "family"], cutoff_date=cutoff_date)
        .sort_values(["region", "raw_failure_pct"], ascending=[True, False])
        .reset_index(drop=True)
    )


def reliability_by_batch(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    small_batch_threshold: int = SMALL_BATCH_THRESHOLD,
    cutoff_date: pd.Timestamp = ANALYSIS_CUTOFF,
) -> pd.DataFrame:
    """Batch-level summary preserving missing risk multipliers as NaN (never 0)."""
    df = _grouped_reliability(units, failures, ["batch_id", "product_id", "region"], cutoff_date=cutoff_date)
    if df.empty:
        df["batch_risk_multiplier"] = pd.Series(dtype=float)
        df["is_small_batch"] = pd.Series(dtype=bool)
        return df

    if not failures.empty and "batch_risk_multiplier" in failures.columns:
        mult = (
            failures.groupby(["batch_id", "product_id", "region"], as_index=False)["batch_risk_multiplier"]
            .max()
        )
        df = df.merge(mult, on=["batch_id", "product_id", "region"], how="left")
    else:
        df["batch_risk_multiplier"] = np.nan

    df["is_small_batch"] = df["total_units"] < small_batch_threshold
    return df.sort_values("raw_failure_pct", ascending=False).reset_index(drop=True)


def failure_mode_summary(
    failures: pd.DataFrame,
    failure_modes: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Failure counts, share of failures, and optional FMEA/RPN metadata."""
    if failures.empty:
        return pd.DataFrame(columns=["failure_mode", "failure_count", "failure_share_pct"])

    counts = (
        failures.groupby("failure_mode", as_index=False)["unit_id"]
        .nunique()
        .rename(columns={"unit_id": "failure_count"})
    )
    total = float(counts["failure_count"].sum())
    counts["failure_share_pct"] = (counts["failure_count"] / total) * 100.0 if total > 0 else np.nan
    if failure_modes is not None:
        counts = counts.merge(failure_modes, on="failure_mode", how="left")
    return counts.sort_values("failure_count", ascending=False).reset_index(drop=True)


def failure_age_summary(failures: pd.DataFrame) -> pd.DataFrame:
    """Summary statistics of failure age in days by product (failed units only)."""
    if failures.empty:
        return pd.DataFrame(
            columns=["product_id", "failure_count", "mean_age", "median_age", "min_age", "max_age", "std_age"]
        )
    return (
        failures.groupby("product_id", as_index=False)["failure_age_days"]
        .agg(
            failure_count="count",
            mean_age="mean",
            median_age="median",
            min_age="min",
            max_age="max",
            std_age="std",
        )
        .sort_values("median_age")
        .reset_index(drop=True)
    )


def monthly_failure_trend(failures: pd.DataFrame, date_col: str = "failure_date") -> pd.DataFrame:
    """Monthly failure count trend on the chosen date column."""
    if failures.empty or date_col not in failures.columns:
        return pd.DataFrame(columns=["month", "failure_count"])
    valid = failures.dropna(subset=[date_col]).copy()
    valid["month"] = pd.to_datetime(valid[date_col]).dt.to_period("M").dt.to_timestamp()
    return (
        valid.groupby("month", as_index=False)["unit_id"]
        .nunique()
        .rename(columns={"unit_id": "failure_count"})
        .sort_values("month")
        .reset_index(drop=True)
    )
