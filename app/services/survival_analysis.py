"""Kaplan-Meier and parametric survival analysis using lifelines."""

from collections.abc import Iterable

import numpy as np
import pandas as pd
from lifelines import ExponentialFitter, KaplanMeierFitter, LogNormalFitter, WeibullFitter

from app.config.settings import ANALYSIS_CUTOFF, COMMON_HORIZON_DAYS, SURVIVAL_MILESTONES


def build_survival_dataset(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    cutoff_date: pd.Timestamp = ANALYSIS_CUTOFF,
    method: str = "python",
    horizon_days: int = COMMON_HORIZON_DAYS,
) -> pd.DataFrame:
    """Construct right-censored survival dataset (one row per registered unit).

    Parameters
    ----------
    method:
        ``"python"`` (primary, matches 07_reliability_analysis.py):
            Censors non-failed units at ``min(warranty_end_date, cutoff_date)``.
        ``"sql"`` (reference, matches 10_sql_reliability_analysis.sql):
            Caps follow-up at ``min(horizon_days, max(0, cutoff_date - install_date))``
            without applying ``warranty_end_date`` censoring.
    """
    if method not in {"python", "sql"}:
        raise ValueError(f"Unsupported survival method '{method}'. Use 'python' or 'sql'.")

    cutoff = pd.Timestamp(cutoff_date).normalize()
    u = units[["unit_id", "product_id", "model", "family", "region", "installation_date", "warranty_end_date"]].copy()
    u["installation_date"] = pd.to_datetime(u["installation_date"], errors="coerce").dt.normalize()
    u["warranty_end_date"] = pd.to_datetime(u["warranty_end_date"], errors="coerce").dt.normalize()

    if failures.empty:
        df = u.copy()
        df["failure_date"] = pd.NaT
        df["failure_age_days"] = np.nan
    else:
        f = failures[["unit_id", "failure_date", "failure_age_days"]].copy()
        f["failure_date"] = pd.to_datetime(f["failure_date"], errors="coerce").dt.normalize()
        f = f.sort_values("failure_date").drop_duplicates(subset=["unit_id"], keep="first")
        df = u.merge(f, on="unit_id", how="left", validate="one_to_one")

    if method == "python":
        df["observation_end_date"] = df["warranty_end_date"].where(df["warranty_end_date"] < cutoff, cutoff)
        df["event_observed"] = (
            df["failure_date"].notna() & (df["failure_date"] <= df["observation_end_date"])
        ).astype(int)
        actual_end = df["observation_end_date"].where(df["event_observed"] == 0, df["failure_date"])
        df["duration_days"] = (actual_end - df["installation_date"]).dt.days.astype(float).clip(lower=0.0)
    else:
        followup = np.minimum(
            float(horizon_days),
            np.maximum(0.0, (cutoff - df["installation_date"]).dt.days.astype(float)),
        )
        df["event_observed"] = (df["failure_age_days"].notna() & (df["failure_age_days"] <= followup)).astype(int)
        df["duration_days"] = np.where(df["event_observed"] == 1, df["failure_age_days"], followup).astype(float)

    return df


def apply_common_horizon(survival_df: pd.DataFrame, horizon_days: int = COMMON_HORIZON_DAYS) -> pd.DataFrame:
    """Clip durations at ``horizon_days`` and right-censor events occurring after the horizon."""
    out = survival_df.copy()
    out["duration_horizon"] = out["duration_days"].clip(upper=float(horizon_days))
    out["event_horizon"] = (
        (out["event_observed"] == 1) & (out["duration_days"] <= float(horizon_days))
    ).astype(int)
    return out


def fit_kaplan_meier(
    survival_df: pd.DataFrame,
    label: str = "Overall",
    milestones: Iterable[int] = SURVIVAL_MILESTONES,
) -> dict[str, object]:
    """Fit Kaplan-Meier survival curve and compute checkpoint table."""
    if survival_df.empty:
        return {
            "label": label,
            "n_units": 0,
            "n_events": 0,
            "n_censored": 0,
            "median_survival_days": np.nan,
            "curve": pd.DataFrame(columns=["day", "survival_pct", "ci_lower_pct", "ci_upper_pct"]),
            "checkpoints": pd.DataFrame(columns=["label", "day", "survival_pct", "failure_pct", "units_at_risk"]),
        }

    kmf = KaplanMeierFitter()
    kmf.fit(survival_df["duration_days"], event_observed=survival_df["event_observed"], label=label)

    sf = kmf.survival_function_.reset_index()
    sf.columns = ["day", "survival_prob"]
    ci = kmf.confidence_interval_.reset_index()
    ci.columns = ["day", "ci_lower", "ci_upper"]
    curve = sf.merge(ci, on="day", how="left")
    curve["survival_pct"] = curve["survival_prob"] * 100.0
    curve["ci_lower_pct"] = curve["ci_lower"] * 100.0
    curve["ci_upper_pct"] = curve["ci_upper"] * 100.0
    curve = curve[["day", "survival_pct", "ci_lower_pct", "ci_upper_pct"]]

    checkpoint_rows = []
    for day in milestones:
        surv_prob = float(kmf.predict(day))
        checkpoint_rows.append(
            {
                "label": label,
                "day": int(day),
                "survival_pct": surv_prob * 100.0,
                "failure_pct": (1.0 - surv_prob) * 100.0,
                "units_at_risk": int((survival_df["duration_days"] >= day).sum()),
            }
        )

    return {
        "label": label,
        "n_units": int(len(survival_df)),
        "n_events": int(survival_df["event_observed"].sum()),
        "n_censored": int((survival_df["event_observed"] == 0).sum()),
        "median_survival_days": float(kmf.median_survival_time_),
        "curve": curve,
        "checkpoints": pd.DataFrame(checkpoint_rows),
    }


def compare_km_methods_day720(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    cutoff_date: pd.Timestamp = ANALYSIS_CUTOFF,
    horizon_days: int = COMMON_HORIZON_DAYS,
) -> pd.DataFrame:
    """Reproduce both Python (primary) and SQL (reference) Day-720 KM estimates side-by-side."""
    py_df = build_survival_dataset(units, failures, cutoff_date=cutoff_date, method="python", horizon_days=horizon_days)
    sql_df = build_survival_dataset(units, failures, cutoff_date=cutoff_date, method="sql", horizon_days=horizon_days)

    rows = []
    for group_name in ["Overall", "MCB", "MCCB"]:
        if group_name == "Overall":
            sub_py, sub_sql = py_df, sql_df
        else:
            sub_py = py_df[py_df["family"] == group_name]
            sub_sql = sql_df[sql_df["family"] == group_name]

        res_py = fit_kaplan_meier(sub_py, label=group_name, milestones=(horizon_days,))
        res_sql = fit_kaplan_meier(sub_sql, label=group_name, milestones=(horizon_days,))
        py_pct = float(res_py["checkpoints"]["survival_pct"].iloc[0]) if not res_py["checkpoints"].empty else np.nan
        sql_pct = float(res_sql["checkpoints"]["survival_pct"].iloc[0]) if not res_sql["checkpoints"].empty else np.nan
        py_risk = int(res_py["checkpoints"]["units_at_risk"].iloc[0]) if not res_py["checkpoints"].empty else 0
        sql_risk = int(res_sql["checkpoints"]["units_at_risk"].iloc[0]) if not res_sql["checkpoints"].empty else 0

        rows.append(
            {
                "group": group_name,
                "python_survival_pct": py_pct,
                "sql_survival_pct": sql_pct,
                "diff_sql_minus_py_pp": sql_pct - py_pct,
                "python_at_risk_720": py_risk,
                "sql_at_risk_720": sql_risk,
            }
        )
    return pd.DataFrame(rows)


def fit_parametric_models(
    survival_df: pd.DataFrame,
    group_label: str,
    horizon_days: int = COMMON_HORIZON_DAYS,
) -> pd.DataFrame:
    """Fit Exponential, Weibull, and Log-normal models on a single family/group horizon dataset.

    Note: AIC values are comparable ONLY within the same ``group_label`` dataset.
    """
    h = apply_common_horizon(survival_df, horizon_days=horizon_days)
    if h.empty or int(h["event_horizon"].sum()) < 2:
        return pd.DataFrame(
            columns=[
                "group",
                "distribution",
                "aic",
                "delta_aic",
                "aic_rank",
                "param_summary",
                "weibull_beta",
                "weibull_beta_ci_low",
                "weibull_beta_ci_high",
                "weibull_eta_days",
                "ci_includes_one",
            ]
        )

    durations = h["duration_horizon"].clip(lower=1e-6)
    events = h["event_horizon"]

    exp_m = ExponentialFitter().fit(durations, event_observed=events, label="Exponential")
    weib_m = WeibullFitter().fit(durations, event_observed=events, label="Weibull")
    logn_m = LogNormalFitter().fit(durations, event_observed=events, label="Log-normal")

    beta_low = float(weib_m.summary.loc["rho_", "coef lower 95%"])
    beta_high = float(weib_m.summary.loc["rho_", "coef upper 95%"])
    beta_val = float(weib_m.rho_)

    rows = [
        {
            "group": group_label,
            "distribution": "Exponential",
            "aic": float(exp_m.AIC_),
            "param_summary": f"lambda = {exp_m.lambda_:,.2f} days",
            "weibull_beta": np.nan,
            "weibull_beta_ci_low": np.nan,
            "weibull_beta_ci_high": np.nan,
            "weibull_eta_days": np.nan,
            "ci_includes_one": None,
        },
        {
            "group": group_label,
            "distribution": "Weibull",
            "aic": float(weib_m.AIC_),
            "param_summary": f"beta = {beta_val:.4f} (95% CI [{beta_low:.4f}, {beta_high:.4f}]), eta = {weib_m.lambda_:,.2f} days",
            "weibull_beta": beta_val,
            "weibull_beta_ci_low": beta_low,
            "weibull_beta_ci_high": beta_high,
            "weibull_eta_days": float(weib_m.lambda_),
            "ci_includes_one": bool(beta_low <= 1.0 <= beta_high),
        },
        {
            "group": group_label,
            "distribution": "Log-normal",
            "aic": float(logn_m.AIC_),
            "param_summary": f"mu = {logn_m.mu_:.4f}, sigma = {logn_m.sigma_:.4f}",
            "weibull_beta": np.nan,
            "weibull_beta_ci_low": np.nan,
            "weibull_beta_ci_high": np.nan,
            "weibull_eta_days": np.nan,
            "ci_includes_one": None,
        },
    ]

    df = pd.DataFrame(rows)
    df["delta_aic"] = df["aic"] - df["aic"].min()
    df["aic_rank"] = df["aic"].rank(method="min").astype(int)
    return df.sort_values("aic").reset_index(drop=True)
