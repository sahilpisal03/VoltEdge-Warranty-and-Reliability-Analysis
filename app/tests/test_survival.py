"""Unit and baseline reconciliation tests for survival_analysis."""

import pandas as pd
import pytest

from app.services.data_loader import load_all_tables
from app.services.survival_analysis import (
    apply_common_horizon,
    build_survival_dataset,
    compare_km_methods_day720,
    fit_kaplan_meier,
    fit_parametric_models,
)


@pytest.fixture(scope="module")
def tables() -> dict[str, pd.DataFrame]:
    return load_all_tables()


def test_survival_dataset_construction(tables: dict[str, pd.DataFrame]) -> None:
    surv = build_survival_dataset(tables["units"], tables["failures"], method="python")
    assert len(surv) == 41390
    assert surv["unit_id"].is_unique
    assert int(surv["event_observed"].sum()) == 1230
    assert (surv["duration_days"] > 0).all()

    horizon = apply_common_horizon(surv, horizon_days=720)
    assert int(horizon["event_horizon"].sum()) == 1176
    # 54 failures occur after Day 720 (53 MCCB, 1 MCB).
    post_720 = horizon[(horizon["event_observed"] == 1) & (horizon["event_horizon"] == 0)]
    assert len(post_720) == 54
    assert post_720["family"].value_counts().to_dict() == {"MCCB": 53, "MCB": 1}


def test_python_km_checkpoints(tables: dict[str, pd.DataFrame]) -> None:
    surv = build_survival_dataset(tables["units"], tables["failures"], method="python")
    overall = fit_kaplan_meier(surv, label="Overall")["checkpoints"].set_index("day")["survival_pct"]
    assert overall.loc[90] == pytest.approx(99.5772, abs=0.001)
    assert overall.loc[180] == pytest.approx(99.1834, abs=0.001)
    assert overall.loc[365] == pytest.approx(98.3774, abs=0.001)
    assert overall.loc[540] == pytest.approx(97.4953, abs=0.001)
    assert overall.loc[720] == pytest.approx(96.7161, abs=0.001)


def test_sql_vs_python_day720_reconciliation(tables: dict[str, pd.DataFrame]) -> None:
    cmp_df = compare_km_methods_day720(tables["units"], tables["failures"]).set_index("group")
    assert cmp_df.loc["Overall", "python_survival_pct"] == pytest.approx(96.7161, abs=0.001)
    assert cmp_df.loc["Overall", "sql_survival_pct"] == pytest.approx(96.7429, abs=0.001)
    assert cmp_df.loc["MCB", "python_survival_pct"] == pytest.approx(96.9524, abs=0.001)
    assert cmp_df.loc["MCB", "sql_survival_pct"] == pytest.approx(96.9865, abs=0.001)
    assert cmp_df.loc["MCCB", "python_survival_pct"] == pytest.approx(96.0110, abs=0.001)
    assert cmp_df.loc["MCCB", "sql_survival_pct"] == pytest.approx(96.0110, abs=0.001)


def test_parametric_models_within_family(tables: dict[str, pd.DataFrame]) -> None:
    surv = build_survival_dataset(tables["units"], tables["failures"], method="python")

    mcb = fit_parametric_models(surv[surv["family"] == "MCB"], group_label="MCB")
    assert list(mcb["distribution"]) == ["Exponential", "Weibull", "Log-normal"]
    mcb_w = mcb[mcb["distribution"] == "Weibull"].iloc[0]
    assert mcb_w["weibull_beta"] == pytest.approx(1.0329, abs=0.001)
    assert mcb_w["ci_includes_one"] is True or bool(mcb_w["ci_includes_one"]) is True

    mccb = fit_parametric_models(surv[surv["family"] == "MCCB"], group_label="MCCB")
    assert list(mccb["distribution"]) == ["Exponential", "Weibull", "Log-normal"]
    mccb_w = mccb[mccb["distribution"] == "Weibull"].iloc[0]
    assert mccb_w["weibull_beta"] == pytest.approx(0.9401, abs=0.001)
    assert bool(mccb_w["ci_includes_one"]) is True
