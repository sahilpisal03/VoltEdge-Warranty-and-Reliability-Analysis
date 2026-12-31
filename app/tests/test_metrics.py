"""Unit and baseline regression tests for reliability, warranty, and insight services."""

import math

import numpy as np
import pandas as pd
import pytest

from app.services.data_loader import load_all_tables
from app.services.insight_generator import format_inr, generate_executive_insights
from app.services.reliability_metrics import (
    apply_unit_filters,
    failure_mode_summary,
    reliability_by_batch,
    reliability_by_family,
    reliability_by_product,
    reliability_by_region,
    summarize_reliability,
)
from app.services.warranty_metrics import (
    apply_claim_filters,
    claims_by_product,
    claims_by_status,
    rejection_reason_summary,
    summarize_warranty,
)


@pytest.fixture(scope="module")
def tables() -> dict[str, pd.DataFrame]:
    return load_all_tables()


def test_baseline_reliability_summary(tables: dict[str, pd.DataFrame]) -> None:
    s = summarize_reliability(tables["units"], tables["failures"])
    assert s["total_units"] == 41390
    assert s["failed_units"] == 1230
    assert s["raw_failure_pct"] == pytest.approx(2.9717, abs=0.01)


def test_family_and_product_reliability_baselines(tables: dict[str, pd.DataFrame]) -> None:
    fam = reliability_by_family(tables["units"], tables["failures"]).set_index("family")
    assert fam.loc["MCB", "total_units"] == 31067
    assert fam.loc["MCB", "failed_units"] == 822
    assert fam.loc["MCB", "raw_failure_pct"] == pytest.approx(2.65, abs=0.01)
    assert fam.loc["MCB", "failures_per_1000_unit_years"] == pytest.approx(15.70, abs=0.05)

    assert fam.loc["MCCB", "total_units"] == 10323
    assert fam.loc["MCCB", "failed_units"] == 408
    assert fam.loc["MCCB", "raw_failure_pct"] == pytest.approx(3.95, abs=0.01)
    assert fam.loc["MCCB", "failures_per_1000_unit_years"] == pytest.approx(20.57, abs=0.05)

    prod = reliability_by_product(tables["units"], tables["failures"], tables["products"])
    assert len(prod) == 6
    assert prod.iloc[0]["product_id"] == "VE-MCCB-250"
    assert prod.iloc[-1]["product_id"] == "VE-MCB-016"


def test_zero_denominator_safety() -> None:
    empty_units = pd.DataFrame(
        columns=["unit_id", "product_id", "model", "family", "region", "batch_id", "installation_date", "warranty_end_date"]
    )
    empty_failures = pd.DataFrame(
        columns=["unit_id", "failure_date", "failure_mode", "failure_age_days", "batch_risk_multiplier"]
    )
    s = summarize_reliability(empty_units, empty_failures)
    assert s["total_units"] == 0
    assert math.isnan(s["raw_failure_pct"])
    assert math.isnan(s["failures_per_1000_unit_years"])


def test_missing_batch_risk_multiplier_preserved_as_nan(tables: dict[str, pd.DataFrame]) -> None:
    batches = reliability_by_batch(tables["units"], tables["failures"], small_batch_threshold=30)
    zero_fail_batches = batches[batches["failed_units"] == 0]
    if not zero_fail_batches.empty:
        assert zero_fail_batches["batch_risk_multiplier"].isna().all()
    assert "is_small_batch" in batches.columns


def test_failure_mode_filter_preserves_unit_denominator(tables: dict[str, pd.DataFrame]) -> None:
    u_filt, f_filt = apply_unit_filters(
        tables["units"],
        tables["failures"],
        failure_modes=["Contact overheating"],
    )
    assert u_filt["unit_id"].nunique() == 41390
    assert f_filt["unit_id"].nunique() == 287


def test_baseline_warranty_summary(tables: dict[str, pd.DataFrame]) -> None:
    w = summarize_warranty(tables["claims"], failed_unit_count=1230)
    assert w["total_claims"] == 934
    assert w["approved_claims"] == 817
    assert w["rejected_claims"] == 117
    assert w["approval_rate_pct"] == pytest.approx(87.47, abs=0.01)
    assert w["rejection_rate_pct"] == pytest.approx(12.53, abs=0.01)
    assert w["total_warranty_cost"] == pytest.approx(3137770.85, abs=0.01)
    assert w["approved_warranty_cost"] == pytest.approx(3108520.85, abs=0.01)
    assert w["rejected_warranty_cost"] == pytest.approx(29250.00, abs=0.01)
    assert w["avg_resolution_days"] == pytest.approx(16.69, abs=0.05)

    # Duplicate claim rows must not inflate warranty cost.
    dup_claims = pd.concat([tables["claims"], tables["claims"].iloc[[0]]], ignore_index=True)
    w_dup = summarize_warranty(dup_claims)
    assert w_dup["total_claims"] == 934
    assert w_dup["total_warranty_cost"] == pytest.approx(3137770.85, abs=0.01)


def test_claim_status_filter_and_rejection_reasons(tables: dict[str, pd.DataFrame]) -> None:
    rej_only = apply_claim_filters(tables["claims"], claim_statuses=["Rejected"])
    assert len(rej_only) == 117
    # Unrelated registered-unit population remains 41,390.
    assert tables["units"]["unit_id"].nunique() == 41390

    reasons = rejection_reason_summary(tables["claims"])
    assert int(reasons["rejected_claims"].sum()) == 117

    statuses = claims_by_status(tables["claims"])
    assert int(statuses["claim_count"].sum()) == 934


def test_insights_and_inr_formatting(tables: dict[str, pd.DataFrame]) -> None:
    assert format_inr(3137770.85) == "₹31,37,770.85"
    insights = generate_executive_insights(
        rel_summary=summarize_reliability(tables["units"], tables["failures"]),
        product_rel=reliability_by_product(tables["units"], tables["failures"]),
        family_rel=reliability_by_family(tables["units"], tables["failures"]),
        region_rel=reliability_by_region(tables["units"], tables["failures"]),
        mode_summary=failure_mode_summary(tables["failures"], tables["failure_modes"]),
        warranty_summary=summarize_warranty(tables["claims"]),
        product_claims=claims_by_product(tables["claims"]),
        batch_rel=reliability_by_batch(tables["units"], tables["failures"]),
    )
    assert len(insights) >= 5
    assert any("VE-MCCB-250" in line for line in insights)
    assert any("MCCB" in line for line in insights)
    assert any("Contact overheating" in line for line in insights)
