"""Warranty claims, approval/rejection, cost, and resolution-time analytics."""

from collections.abc import Iterable

import numpy as np
import pandas as pd


def apply_claim_filters(
    claims: pd.DataFrame,
    *,
    families: Iterable[str] | None = None,
    products: Iterable[str] | None = None,
    regions: Iterable[str] | None = None,
    batches: Iterable[str] | None = None,
    failure_modes: Iterable[str] | None = None,
    claim_statuses: Iterable[str] | None = None,
    claim_date_range: tuple[pd.Timestamp, pd.Timestamp] | None = None,
) -> pd.DataFrame:
    """Filter warranty claims without altering any external unit registry population."""
    c = claims.copy()
    if families is not None:
        c = c[c["family"].isin(list(families))]
    if products is not None:
        c = c[c["product_id"].isin(list(products))]
    if regions is not None:
        c = c[c["region"].isin(list(regions))]
    if batches is not None:
        c = c[c["batch_id"].isin(list(batches))]
    if failure_modes is not None:
        c = c[c["failure_mode"].isin(list(failure_modes))]
    if claim_statuses is not None:
        c = c[c["claim_status"].isin(list(claim_statuses))]
    if claim_date_range is not None:
        start, end = pd.Timestamp(claim_date_range[0]).normalize(), pd.Timestamp(claim_date_range[1]).normalize()
        c = c[c["claim_date"].dt.normalize().between(start, end)]
    return c


def _deduplicate_claims(claims: pd.DataFrame) -> pd.DataFrame:
    """Ensure unique claim_id rows so warranty_cost is never double-counted."""
    if claims.empty:
        return claims
    return claims.drop_duplicates(subset=["claim_id"], keep="first")


def summarize_warranty(
    claims: pd.DataFrame,
    failed_unit_count: int | None = None,
) -> dict[str, float | int]:
    """Compute warranty KPIs strictly over unique claim_id records.

    No pending-claim, backlog, or SLA metrics are produced because the source
    dataset does not contain those fields.
    """
    c = _deduplicate_claims(claims)
    total_claims = int(len(c))
    if total_claims == 0:
        return {
            "total_claims": 0,
            "claimed_units": 0,
            "approved_claims": 0,
            "rejected_claims": 0,
            "approval_rate_pct": np.nan,
            "rejection_rate_pct": np.nan,
            "claim_rate_pct": np.nan,
            "total_warranty_cost": 0.0,
            "approved_warranty_cost": 0.0,
            "rejected_warranty_cost": 0.0,
            "avg_claim_cost": np.nan,
            "avg_approved_claim_cost": np.nan,
            "avg_resolution_days": np.nan,
            "median_resolution_days": np.nan,
        }

    approved = c[c["claim_status"] == "Approved"]
    rejected = c[c["claim_status"] == "Rejected"]
    claimed_units = int(c["unit_id"].nunique())
    claim_rate = (
        float((claimed_units / failed_unit_count) * 100.0)
        if failed_unit_count is not None and failed_unit_count > 0
        else np.nan
    )

    return {
        "total_claims": total_claims,
        "claimed_units": claimed_units,
        "approved_claims": int(len(approved)),
        "rejected_claims": int(len(rejected)),
        "approval_rate_pct": float((len(approved) / total_claims) * 100.0),
        "rejection_rate_pct": float((len(rejected) / total_claims) * 100.0),
        "claim_rate_pct": claim_rate,
        "total_warranty_cost": float(c["warranty_cost"].sum()),
        "approved_warranty_cost": float(approved["warranty_cost"].sum()),
        "rejected_warranty_cost": float(rejected["warranty_cost"].sum()),
        "avg_claim_cost": float(c["warranty_cost"].mean()),
        "avg_approved_claim_cost": float(approved["warranty_cost"].mean()) if not approved.empty else np.nan,
        "avg_resolution_days": float(c["resolution_days"].mean()),
        "median_resolution_days": float(c["resolution_days"].median()),
    }


def claims_by_status(claims: pd.DataFrame) -> pd.DataFrame:
    """Breakdown of claims and cost by approval status."""
    c = _deduplicate_claims(claims)
    if c.empty:
        return pd.DataFrame(columns=["claim_status", "claim_count", "claim_pct", "total_cost", "avg_cost"])
    out = (
        c.groupby("claim_status", as_index=False)
        .agg(
            claim_count=("claim_id", "nunique"),
            total_cost=("warranty_cost", "sum"),
            avg_cost=("warranty_cost", "mean"),
        )
    )
    out["claim_pct"] = (out["claim_count"] / float(out["claim_count"].sum())) * 100.0
    return out.sort_values("claim_count", ascending=False).reset_index(drop=True)


def rejection_reason_summary(claims: pd.DataFrame) -> pd.DataFrame:
    """Breakdown of rejected claims by documented rejection_reason (leaves approved NaNs untouched)."""
    c = _deduplicate_claims(claims)
    rejected = c[c["claim_status"] == "Rejected"]
    if rejected.empty:
        return pd.DataFrame(columns=["rejection_reason", "rejected_claims", "rejection_pct", "total_cost"])
    out = (
        rejected.groupby("rejection_reason", dropna=False, as_index=False)
        .agg(
            rejected_claims=("claim_id", "nunique"),
            total_cost=("warranty_cost", "sum"),
        )
    )
    out["rejection_pct"] = (out["rejected_claims"] / float(len(rejected))) * 100.0
    return out.sort_values("rejected_claims", ascending=False).reset_index(drop=True)


def _claims_grouped(claims: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    c = _deduplicate_claims(claims)
    if c.empty:
        return pd.DataFrame(
            columns=group_cols
            + ["claimed_units", "total_claims", "approved_claims", "rejected_claims", "total_warranty_cost", "avg_resolution_days"]
        )
    return (
        c.groupby(group_cols, as_index=False)
        .agg(
            claimed_units=("unit_id", "nunique"),
            total_claims=("claim_id", "nunique"),
            approved_claims=("claim_status", lambda s: int((s == "Approved").sum())),
            rejected_claims=("claim_status", lambda s: int((s == "Rejected").sum())),
            total_warranty_cost=("warranty_cost", "sum"),
            avg_resolution_days=("resolution_days", "mean"),
        )
    )


def claims_by_product(claims: pd.DataFrame) -> pd.DataFrame:
    return _claims_grouped(claims, ["product_id", "model", "family"]).sort_values(
        "total_warranty_cost", ascending=False
    ).reset_index(drop=True)


def claims_by_region(claims: pd.DataFrame) -> pd.DataFrame:
    return _claims_grouped(claims, ["region"]).sort_values("total_warranty_cost", ascending=False).reset_index(drop=True)


def claims_by_failure_mode(claims: pd.DataFrame) -> pd.DataFrame:
    return _claims_grouped(claims, ["failure_mode"]).sort_values("total_warranty_cost", ascending=False).reset_index(drop=True)


def monthly_warranty_cost_trend(claims: pd.DataFrame) -> pd.DataFrame:
    """Monthly claim volume and total warranty cost by claim_date."""
    c = _deduplicate_claims(claims).dropna(subset=["claim_date"]).copy()
    if c.empty:
        return pd.DataFrame(columns=["month", "total_claims", "total_warranty_cost"])
    c["month"] = pd.to_datetime(c["claim_date"]).dt.to_period("M").dt.to_timestamp()
    return (
        c.groupby("month", as_index=False)
        .agg(
            total_claims=("claim_id", "nunique"),
            total_warranty_cost=("warranty_cost", "sum"),
        )
        .sort_values("month")
        .reset_index(drop=True)
    )
