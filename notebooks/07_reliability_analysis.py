from pathlib import Path
import matplotlib.pyplot as plt
from lifelines import ExponentialFitter, KaplanMeierFitter, LogNormalFitter, WeibullFitter
import numpy as np
import pandas as pd

# Configuration
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
SAVE_FIG = BASE_DIR / "notebooks" / "outputs" / "plots"
DATA_CUTOFF = pd.Timestamp("2026-12-31").normalize()
MILESTONES = [90, 180, 365, 540, 720]
COMMON_HORIZON = 720

UNIT_DATE_COLS = ["shipment_date", "installation_date", "warranty_end_date"]
FAILURE_DATE_COLS = ["installation_date", "warranty_end_date", "failure_date"]


def save_chart(filename: str) -> None:
    SAVE_FIG.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(SAVE_FIG / filename, dpi=300, bbox_inches="tight")


def parse_dates(df: pd.DataFrame, cols: list[str], normalize: bool = False) -> pd.DataFrame:
    out = df.copy()
    for col in cols:
        if col in out.columns:
            parsed = pd.to_datetime(out[col], errors="coerce")
            out[col] = parsed.dt.normalize() if normalize else parsed
    return out


def add_reliability_metrics(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["failed_units"] = out["failed_units"].fillna(0)
    out["non_failed_units"] = out["total_units"] - out["failed_units"]
    safe_total = out["total_units"].replace(0, np.nan)
    out["failure_proportion_pct"] = (out["failed_units"] / safe_total) * 100
    out["non_failure_proportion_pct"] = (out["non_failed_units"] / safe_total) * 100
    return out


def run_diagnostics(units_raw: pd.DataFrame, failures_raw: pd.DataFrame) -> None:
    u_ts = parse_dates(units_raw, UNIT_DATE_COLS, normalize=False)
    f_ts = parse_dates(failures_raw, FAILURE_DATE_COLS, normalize=False)

    u_cal = parse_dates(units_raw, UNIT_DATE_COLS, normalize=True)
    f_cal = parse_dates(failures_raw, FAILURE_DATE_COLS, normalize=True)

    for name, df in [("unit_registry", units_raw), ("failure_events", failures_raw)]:
        print(f"\n{'=' * 50}\n{name.upper()}\n{'=' * 50}")
        print("Columns:", df.columns.tolist())
        print("\nData types:\n", df.dtypes)
        print("\nSample records:\n", df.head(3).to_string(index=False))

    print("\n1. MISSING DATE VALUES")
    print("Unit Registry:\n", u_ts[UNIT_DATE_COLS].isna().sum())
    print("\nFailure Events:\n", f_ts[FAILURE_DATE_COLS].isna().sum())

    print("\n2. DUPLICATE UNIT IDs")
    print("Unit Registry:", u_ts["unit_id"].duplicated().sum())
    print("Failure Events:", f_ts["unit_id"].duplicated().sum())

    print("\n3. DATE VALIDATION")
    print("Installation before shipment:", (u_ts["installation_date"] < u_ts["shipment_date"]).sum())
    print("Failure before installation:", (f_ts["failure_date"] < f_ts["installation_date"]).sum())

    print("\n4. FAILURES AFTER WARRANTY EXPIRY")
    print((f_cal["failure_date"] > f_cal["warranty_end_date"]).sum())

    print("\n5. FAILURE AGE VALIDATION")
    calc_failure_age = (f_ts["failure_date"] - f_ts["installation_date"]).dt.days
    print("Mismatched failure ages:", (calc_failure_age != f_ts["failure_age_days"]).sum())

    print("\n6. EXPOSURE DIAGNOSTIC (NORMALIZED DATES - REFERENCE ONLY)")
    u_cal["calc_exposure_norm"] = (u_cal["warranty_end_date"] - u_cal["installation_date"]).dt.days
    exp_norm_check = f_cal.merge(u_cal[["unit_id", "calc_exposure_norm"]], on="unit_id", how="left")
    print("Mismatched exposure days:", (exp_norm_check["exposure_days"] != exp_norm_check["calc_exposure_norm"]).sum())

    print("\n7. WARRANTY END TIMESTAMP INSPECTION")
    print(u_ts["warranty_end_date"].dt.strftime("%H:%M:%S").value_counts().head(10))

    print("\n8. EXPOSURE VALIDATION (CUTOFF LOGIC)")
    u_ts["calc_exposure_cutoff"] = (
        u_ts["warranty_end_date"].where(u_ts["warranty_end_date"] < DATA_CUTOFF, DATA_CUTOFF)
        - u_ts["installation_date"]
    ).dt.days.clip(lower=0)

    exp_cutoff = f_ts.merge(
        u_ts[["unit_id", "installation_date", "warranty_end_date", "calc_exposure_cutoff"]],
        on="unit_id",
        how="left",
        suffixes=("_failure", "_unit"),
        validate="one_to_one",
    )
    mismatches = exp_cutoff[exp_cutoff["exposure_days"] != exp_cutoff["calc_exposure_cutoff"]]
    print(exp_cutoff["exposure_days"].eq(exp_cutoff["calc_exposure_cutoff"]).value_counts(dropna=False))
    print("Total mismatches:", len(mismatches))
    if not mismatches.empty:
        print(
            mismatches[
                [
                    "unit_id",
                    "installation_date_unit",
                    "warranty_end_date_unit",
                    "exposure_days",
                    "calc_exposure_cutoff",
                ]
            ].head(15).to_string(index=False)
        )

    print("\n9. CROSS-DATASET DATE CONSISTENCY")
    print("Installation date mismatches:", (exp_cutoff["installation_date_failure"] != exp_cutoff["installation_date_unit"]).sum())
    print("Warranty date mismatches:", (exp_cutoff["warranty_end_date_failure"] != exp_cutoff["warranty_end_date_unit"]).sum())
    print("\nDIAGNOSTICS COMPLETED")


def main() -> None:
    units = pd.read_csv(RAW_DIR / "unit_registry.csv")
    failures = pd.read_csv(RAW_DIR / "failure_events.csv")

    # Product & category reliability summaries
    total_units = units.groupby("product_id", as_index=False)["unit_id"].nunique().rename(columns={"unit_id": "total_units"})
    failed_units = failures.groupby("product_id", as_index=False)["unit_id"].nunique().rename(columns={"unit_id": "failed_units"})

    product_reliability = (
        total_units.merge(failed_units, on="product_id", how="left")
        .pipe(add_reliability_metrics)
        .sort_values("failure_proportion_pct", ascending=False)
    )
    product_reliability["product_category"] = product_reliability["product_id"].str.extract(r"VE-(MCB|MCCB)")

    print("\nPRODUCT RELIABILITY")
    print(product_reliability.round(2).to_string(index=False))

    category_reliability = (
        product_reliability.groupby("product_category", as_index=False)[["total_units", "failed_units"]]
        .sum()
        .pipe(add_reliability_metrics)
    )
    print("\nCATEGORY RELIABILITY")
    print(category_reliability.round(2).to_string(index=False))

    # Failure age summary & histogram
    failure_age_summary = (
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
    )
    print("\nFAILURE AGE SUMMARY")
    print(failure_age_summary.round(2).to_string(index=False))

    plt.figure(figsize=(12, 6))
    for product, group in failures.groupby("product_id"):
        plt.hist(group["failure_age_days"], bins=25, alpha=0.4, label=product)
    plt.xlabel("Failure Age (Days)")
    plt.ylabel("Number of Failed Units")
    plt.title("Failure Age Distribution by Product")
    plt.legend()
    save_chart("failure_age_distribution_by_product.png")

    # Data quality & consistency checks
    run_diagnostics(units, failures)

    # Build survival dataset
    u_clean = parse_dates(units, ["installation_date", "warranty_end_date"], normalize=True)
    f_clean = parse_dates(failures, ["failure_date"], normalize=True)

    survival_data = u_clean.merge(
        f_clean[["unit_id", "failure_date", "failure_mode"]],
        on="unit_id",
        how="left",
        validate="one_to_one",
    )
    survival_data["observation_end_date"] = survival_data["warranty_end_date"].where(
        survival_data["warranty_end_date"] < DATA_CUTOFF, DATA_CUTOFF
    )
    survival_data["event_observed"] = (
        survival_data["failure_date"].notna() & (survival_data["failure_date"] <= survival_data["observation_end_date"])
    ).astype(int)
    actual_end_date = survival_data["observation_end_date"].where(
        survival_data["event_observed"] == 0, survival_data["failure_date"]
    )
    survival_data["duration_days"] = (actual_end_date - survival_data["installation_date"]).dt.days

    # Survival dataset validation
    assert survival_data["unit_id"].is_unique
    assert survival_data["duration_days"].notna().all()
    assert (survival_data["duration_days"] > 0).all()

    observed_failures = survival_data[survival_data["event_observed"] == 1]
    assert observed_failures["failure_date"].notna().all()
    assert (observed_failures["failure_date"] <= observed_failures["observation_end_date"]).all()
    print("Survival dataset validation: PASSED")

    print("\nSURVIVAL DATASET SUMMARY")
    print("Total units:", len(survival_data))
    print("Event counts:\n", survival_data["event_observed"].value_counts())
    print("Event %:\n", survival_data["event_observed"].value_counts(normalize=True).mul(100).round(2))
    print("Duration stats:\n", survival_data["duration_days"].describe().round(2))

    # Overall Kaplan-Meier fit
    overall_kmf = KaplanMeierFitter()
    overall_kmf.fit(
        survival_data["duration_days"],
        event_observed=survival_data["event_observed"],
        label="All Products",
    )

    print("\nKAPLAN-MEIER SURVIVAL ESTIMATES\n", overall_kmf.survival_function_.head(15).round(4))
    print("\nCONFIDENCE INTERVALS\n", overall_kmf.confidence_interval_.head(15).round(4))
    print("\nMEDIAN SURVIVAL TIME:", overall_kmf.median_survival_time_)

    print("\nOVERALL SURVIVAL AT MILESTONES")
    for day in MILESTONES:
        print(f"Day {day}: {overall_kmf.predict(day):.4%}")

    print("\nRISK TABLE AT MILESTONES")
    risk_rows = [0] + MILESTONES
    print(overall_kmf.event_table[["at_risk", "observed", "censored"]].reindex(risk_rows))

    plt.figure(figsize=(12, 6))
    overall_kmf.plot_survival_function(ci_show=True)
    plt.title("Kaplan-Meier Survival Curve - All Products")
    plt.xlabel("Time Since Installation (Days)")
    plt.ylabel("Estimated Survival Probability")
    plt.ylim(0, 1.05)
    plt.grid(alpha=0.3)
    save_chart("km_survival_all_products.png")

    # Kaplan-Meier by product family (single pass for curve + milestone summary)
    family_results = []
    plt.figure(figsize=(12, 6))
    for family in sorted(survival_data["family"].unique()):
        fam_df = survival_data[survival_data["family"] == family]
        fam_kmf = KaplanMeierFitter()
        fam_kmf.fit(fam_df["duration_days"], event_observed=fam_df["event_observed"], label=family)
        fam_kmf.plot_survival_function(ci_show=False)

        for day in MILESTONES:
            surv_prob = fam_kmf.predict(day)
            family_results.append({
                "Family": family,
                "Day": day,
                "Survival Probability (%)": surv_prob * 100,
                "Estimated Failure Probability (%)": (1 - surv_prob) * 100,
                "Units at Risk": int((fam_df["duration_days"] >= day).sum()),
            })

    plt.title("Kaplan-Meier Survival Comparison by Product Family")
    plt.xlabel("Time Since Installation (Days)")
    plt.ylabel("Estimated Survival Probability")
    plt.xlim(0, COMMON_HORIZON)
    plt.ylim(0, 1.05)
    plt.grid(alpha=0.3)
    plt.legend(title="Product Family")
    save_chart("km_survival_by_family.png")

    print("\nSURVIVAL COMPARISON BY PRODUCT FAMILY")
    print(pd.DataFrame(family_results).round(2).to_string(index=False))

    # Horizon-censored survival analysis
    horizon_data = survival_data.copy()
    horizon_data["duration_horizon"] = horizon_data["duration_days"].clip(upper=COMMON_HORIZON)
    horizon_data["event_horizon"] = (
        (horizon_data["event_observed"] == 1) & (horizon_data["duration_days"] <= COMMON_HORIZON)
    ).astype(int)

    print("\nHORIZON DATASET SUMMARY")
    print(
        horizon_data.groupby("family").agg(
            total_units=("unit_id", "nunique"),
            observed_failures=("event_horizon", "sum"),
            censored_units=("event_horizon", lambda s: (s == 0).sum()),
            mean_duration=("duration_horizon", "mean"),
            max_duration=("duration_horizon", "max"),
        )
    )

    weibull_models: dict[str, WeibullFitter] = {}
    print("\nWEIBULL MODEL RESULTS")
    for family in sorted(horizon_data["family"].unique()):
        fam_df = horizon_data[horizon_data["family"] == family]
        wf = WeibullFitter()
        wf.fit(fam_df["duration_horizon"], event_observed=fam_df["event_horizon"], label=family)
        weibull_models[family] = wf

        print(f"\nPRODUCT FAMILY: {family}\n" + "-" * 40)
        print("Shape parameter (rho):", round(wf.rho_, 4))
        print("Scale parameter (lambda):", round(wf.lambda_, 2))
        print("Median survival time:", wf.median_survival_time_)
        print("\nModel summary:\n", wf.summary.round(4))

    plt.figure(figsize=(12, 6))
    for model in weibull_models.values():
        model.plot_survival_function(ci_show=False)
    plt.title("Weibull Survival Comparison by Product Family")
    plt.xlabel("Time Since Installation (Days)")
    plt.ylabel("Estimated Survival Probability")
    plt.xlim(0, COMMON_HORIZON)
    plt.ylim(0, 1.05)
    plt.grid(alpha=0.3)
    plt.legend(title="Product Family")
    save_chart("weibull_survival_by_family.png")

    time_points = np.linspace(1, COMMON_HORIZON, 300)
    plt.figure(figsize=(12, 6))
    for family, model in weibull_models.items():
        beta = model.rho_
        eta = model.lambda_
        hazard = (beta / eta) * ((time_points / eta) ** (beta - 1))
        plt.plot(time_points, hazard, label=family)
    plt.title("Weibull Hazard Function by Product Family")
    plt.xlabel("Time Since Installation (Days)")
    plt.ylabel("Estimated Hazard per Day")
    plt.grid(alpha=0.3)
    plt.legend(title="Product Family")
    save_chart("weibull_hazard_by_family.png")

    # Kaplan-Meier vs. Weibull comparison by family
    comparison_results = []
    for family in sorted(horizon_data["family"].unique()):
        fam_df = horizon_data[horizon_data["family"] == family]

        fam_kmf = KaplanMeierFitter()
        fam_kmf.fit(
            durations=fam_df["duration_horizon"],
            event_observed=fam_df["event_horizon"],
            label="Kaplan-Meier",
        )

        wbf = weibull_models[family]

        plt.figure(figsize=(11, 6))
        fam_kmf.plot_survival_function(ci_show=True, color="blue")
        wbf.plot_survival_function(ci_show=False, color="red")
        plt.title(f"Kaplan-Meier vs Weibull Survival - {family}")
        plt.xlabel("Time Since Installation (Days)")
        plt.ylabel("Estimated Survival Probability")
        plt.xlim(0, COMMON_HORIZON)
        plt.ylim(0.94, 1.005)
        plt.grid(alpha=0.3)
        plt.legend()
        save_chart(f"km_vs_weibull_{family.lower().replace(' ', '_')}.png")

        for day in MILESTONES:
            km_survival = float(fam_kmf.predict(day))
            weibull_survival = float(wbf.predict(day))
            comparison_results.append({
                "Family": family,
                "Day": day,
                "KM Survival (%)": km_survival * 100,
                "Weibull Survival (%)": weibull_survival * 100,
                "Absolute Difference (pp)": abs(km_survival - weibull_survival) * 100,
            })

    comparison_df = pd.DataFrame(comparison_results)
    print("\nKAPLAN-MEIER VS WEIBULL COMPARISON")
    print(comparison_df.round(4).to_string(index=False))

    # Parametric distribution comparison (Weibull, Exponential, Log-normal) via AIC
    distribution_results = []
    parametric_models: dict[str, dict[str, ExponentialFitter | LogNormalFitter | WeibullFitter]] = {}

    for family in sorted(horizon_data["family"].unique()):
        fam_df = horizon_data[horizon_data["family"] == family]

        models: dict[str, ExponentialFitter | LogNormalFitter | WeibullFitter] = {
            "Exponential": ExponentialFitter(),
            "Log-normal": LogNormalFitter(),
            "Weibull": weibull_models[family],
        }
        parametric_models[family] = models

        for model_name, model in models.items():
            if model_name != "Weibull":
                model.fit(
                    durations=fam_df["duration_horizon"],
                    event_observed=fam_df["event_horizon"],
                    label=model_name,
                )

            distribution_results.append({
                "Family": family,
                "Distribution": model_name,
                "AIC": model.AIC_,
            })

    aic_results = pd.DataFrame(distribution_results)
    aic_results["AIC Rank"] = (
        aic_results.groupby("Family")["AIC"]
        .rank(method="min")
        .astype(int)
    )
    aic_results["Delta AIC"] = (
        aic_results["AIC"]
        - aic_results.groupby("Family")["AIC"].transform("min")
    )

    print("\nPARAMETRIC MODEL COMPARISON")
    print(aic_results.sort_values(["Family", "AIC"]).round(2).to_string(index=False))

    print("\nEXPONENTIAL AND LOG-NORMAL MODEL PARAMETERS")

    for family, models in parametric_models.items():
        print(f"\nPRODUCT FAMILY: {family}")
        print("-" * 45)

        for model_name in ["Exponential", "Log-normal"]:
            model = models[model_name]

            print(f"\n{model_name}")
            print(model.summary.round(4))

    # Kaplan-Meier vs parametric survival curves
    for family in sorted(horizon_data["family"].unique()):
        fam_df = horizon_data[horizon_data["family"] == family]

        kmf = KaplanMeierFitter()
        kmf.fit(
            durations=fam_df["duration_horizon"],
            event_observed=fam_df["event_horizon"],
            label="Kaplan-Meier",
        )

        fig, ax = plt.subplots(figsize=(11, 6))
        kmf.plot_survival_function(ax=ax, ci_show=True)

        for model_name, model in parametric_models[family].items():
            model.plot_survival_function(ax=ax, ci_show=False, label=model_name)

        ax.set_xlim(0, COMMON_HORIZON)
        ax.set_ylim(0.94, 1.001)
        ax.set_title(f"{family}: Parametric Models vs Kaplan-Meier")
        ax.set_xlabel("Days Since Installation")
        ax.set_ylabel("Survival Probability")
        ax.legend()
        ax.grid(alpha=0.3)

        save_chart(f"parametric_validation_{family.lower().replace(' ', '_')}.png")

    plt.show()


if __name__ == "__main__":
    main()