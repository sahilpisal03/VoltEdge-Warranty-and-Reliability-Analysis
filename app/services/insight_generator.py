"""Rule-based, strictly data-driven insight generator (no causal claims)."""

import pandas as pd

from app.config.settings import SMALL_BATCH_THRESHOLD


def format_inr(amount: float) -> str:
    """Format a number in Indian numbering style with the INR symbol."""
    neg = amount < 0
    val = abs(amount)
    int_part, dec_part = f"{val:.2f}".split(".")
    if len(int_part) > 3:
        last3 = int_part[-3:]
        rest = int_part[:-3]
        groups = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        int_part = ",".join(reversed(groups)) + "," + last3
    prefix = "-₹" if neg else "₹"
    return f"{prefix}{int_part}.{dec_part}"


def generate_executive_insights(
    *,
    rel_summary: dict[str, float | int],
    product_rel: pd.DataFrame,
    family_rel: pd.DataFrame,
    region_rel: pd.DataFrame,
    mode_summary: pd.DataFrame,
    warranty_summary: dict[str, float | int],
    product_claims: pd.DataFrame,
    batch_rel: pd.DataFrame | None = None,
    small_batch_threshold: int = SMALL_BATCH_THRESHOLD,
) -> list[str]:
    """Generate concise, factual, population-qualified insights from calculated tables."""
    insights: list[str] = []

    if rel_summary.get("total_units", 0) == 0:
        return ["No registered units match the current filter selection."]

    if not product_rel.empty:
        top_prod = product_rel.sort_values("raw_failure_pct", ascending=False).iloc[0]
        insights.append(
            f"Highest observed raw failure proportion by product: {top_prod['product_id']} "
            f"({top_prod['raw_failure_pct']:.2f}%; {int(top_prod['failed_units']):,} failed / "
            f"{int(top_prod['total_units']):,} registered units). "
            "Exposure-adjusted comparison is recommended because warranty durations differ across families."
        )

    if len(family_rel) >= 2:
        top_fam = family_rel.sort_values("failures_per_1000_unit_years", ascending=False).iloc[0]
        other_fam = family_rel.sort_values("failures_per_1000_unit_years", ascending=False).iloc[1]
        insights.append(
            f"{top_fam['family']} shows a higher observed exposure-adjusted failure rate "
            f"({top_fam['failures_per_1000_unit_years']:.2f} per 1,000 unit-years across "
            f"{top_fam['exposure_unit_years']:,.1f} unit-years) than {other_fam['family']} "
            f"({other_fam['failures_per_1000_unit_years']:.2f} per 1,000 unit-years across "
            f"{other_fam['exposure_unit_years']:,.1f} unit-years)."
        )

    if not region_rel.empty:
        top_reg = region_rel.sort_values("raw_failure_pct", ascending=False).iloc[0]
        insights.append(
            f"Highest observed raw failure proportion by region: {top_reg['region']} "
            f"({top_reg['raw_failure_pct']:.2f}%; {int(top_reg['failed_units']):,} failed / "
            f"{int(top_reg['total_units']):,} units)."
        )

    if not mode_summary.empty:
        top_mode = mode_summary.sort_values("failure_count", ascending=False).iloc[0]
        insights.append(
            f"Most frequent recorded failure mode: {top_mode['failure_mode']} "
            f"({int(top_mode['failure_count']):,} of {int(mode_summary['failure_count'].sum()):,} "
            f"failure events, {top_mode['failure_share_pct']:.1f}%). Frequency alone does not establish root cause."
        )

    total_claims = int(warranty_summary.get("total_claims", 0))
    if total_claims > 0:
        insights.append(
            f"Warranty claim approval rate: {warranty_summary['approval_rate_pct']:.2f}% "
            f"({int(warranty_summary['approved_claims']):,} approved / {total_claims:,} total claims); "
            f"total recorded warranty cost is {format_inr(float(warranty_summary['total_warranty_cost']))}."
        )

    if not product_claims.empty:
        top_cost = product_claims.sort_values("total_warranty_cost", ascending=False).iloc[0]
        insights.append(
            f"Highest total warranty cost by product: {top_cost['product_id']} "
            f"({format_inr(float(top_cost['total_warranty_cost']))} across {int(top_cost['total_claims']):,} claims)."
        )

    if batch_rel is not None and not batch_rel.empty:
        small_cnt = int((batch_rel["total_units"] < small_batch_threshold).sum())
        if small_cnt > 0:
            insights.append(
                f"Small-batch note: {small_cnt:,} of {len(batch_rel):,} batches have fewer than "
                f"{small_batch_threshold} registered units; descriptive proportions on small batches should be "
                "interpreted cautiously."
            )

    return insights
