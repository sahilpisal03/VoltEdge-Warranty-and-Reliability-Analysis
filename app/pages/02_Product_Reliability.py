"""VoltEdge — Page 2: Product Reliability Analysis."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import plotly.express as px
import streamlit as st

from app.components.branding import apply_page_setup, render_footer
from app.components.charts import style_figure
from app.components.theme import get_family_colors, get_tokens
from app.components.data_access import get_tables
from app.components.filters import render_unit_filters
from app.components.kpi_cards import fmt_num, fmt_pct, render_kpi_row
from app.components.sidebar import render_sidebar
from app.components.tables import render_download_csv, render_table
from app.config.settings import ANALYSIS_CUTOFF, PALETTE, SMALL_BATCH_THRESHOLD
from app.services.reliability_metrics import (
    apply_unit_filters,
    failure_age_summary,
    monthly_failure_trend,
    reliability_by_batch,
    reliability_by_family,
    reliability_by_product,
    summarize_reliability,
)

st.set_page_config(page_title="VoltEdge | Product Reliability", page_icon="⚡", layout="wide")
render_sidebar()
apply_page_setup(
    "Product Reliability",
    "Compare raw failure proportions, exposure-adjusted failure rates, failure-age distributions, and batch quality.",
)

tables = get_tables()
units, failures, products = tables["units"], tables["failures"], tables["products"]

flt = render_unit_filters(units, failures, key_prefix="rel", include_date_range=True, date_col="installation_date")
u_filt, f_filt = apply_unit_filters(
    units,
    failures,
    families=flt["families"],
    products=flt["products"],
    regions=flt["regions"],
    install_date_range=flt["install_date_range"],
)

summary = summarize_reliability(u_filt, f_filt)
render_kpi_row(
    [
        {"label": "Registered Units", "value": f"{int(summary['total_units']):,}", "subtext": "Filtered unit population"},
        {"label": "Recorded Failures", "value": f"{int(summary['failed_units']):,}", "subtext": "Unique failed units", "tone": "warning"},
        {"label": "Raw Failure Proportion", "value": fmt_pct(float(summary["raw_failure_pct"])), "subtext": "Descriptive only", "tone": "critical"},
        {"label": "Failures / 1,000 Unit-Yrs", "value": fmt_num(float(summary["failures_per_1000_unit_years"])), "subtext": "Exposure-adjusted", "tone": "accent"},
        {"label": "Unit-Years of Exposure", "value": fmt_num(float(summary["exposure_unit_years"]), 1), "subtext": f"Cutoff {ANALYSIS_CUTOFF.strftime('%d %b %Y')}"},
        {"label": "Median Failure Age", "value": f"{fmt_num(float(summary['median_failure_age_days']), 0)} d", "subtext": "Failed units only"},
    ]
)

if u_filt.empty:
    st.info("No registered units match the selected filters. Adjust or reset filters above.")
    render_footer()
    st.stop()

st.markdown(
    '<div class="ve-note"><strong>Exposure calculation:</strong> Failed units contribute exposure from '
    '<code>installation_date → failure_date</code>. Non-failed units contribute exposure from '
    '<code>installation_date → min(warranty_end_date, 2026-12-31)</code>.</div>',
    unsafe_allow_html=True,
)

prod_rel = reliability_by_product(u_filt, f_filt, products)
fam_rel = reliability_by_family(u_filt, f_filt)

fam_colors = get_family_colors()
tokens = get_tokens()

c1, c2 = st.columns(2)
with c1:
    fig_exp = px.bar(
        prod_rel.sort_values("failures_per_1000_unit_years"),
        x="failures_per_1000_unit_years",
        y="product_id",
        color="family",
        orientation="h",
        color_discrete_map=fam_colors,
        hover_data={"product_model": True, "total_units": ":,", "failed_units": ":,", "exposure_unit_years": ":,.1f"},
        labels={"failures_per_1000_unit_years": "Failures / 1,000 Unit-Years", "product_id": ""},
    )
    fig_exp.update_traces(texttemplate="%{x:.2f}", textposition="outside", cliponaxis=False)
    style_figure(fig_exp, title="Exposure-Adjusted Failure Rate by Product", height=360)
    st.plotly_chart(fig_exp, width="stretch")

with c2:
    fig_fam = px.bar(
        fam_rel,
        x="family",
        y="raw_failure_pct",
        color="family",
        color_discrete_map=fam_colors,
        hover_data={"total_units": ":,", "failed_units": ":,", "failures_per_1000_unit_years": ":.2f"},
        labels={"raw_failure_pct": "Raw Failure Proportion (%)", "family": ""},
    )
    fig_fam.update_traces(texttemplate="%{y:.2f}%", textposition="outside", cliponaxis=False)
    style_figure(fig_fam, title="MCB vs MCCB Raw Failure Proportion", height=360)
    st.plotly_chart(fig_fam, width="stretch")

# Failure age distribution & monthly trend
c3, c4 = st.columns(2)
with c3:
    if not f_filt.empty:
        fig_age = px.histogram(
            f_filt,
            x="failure_age_days",
            color="family",
            nbins=28,
            barmode="overlay",
            opacity=0.65,
            color_discrete_map=fam_colors,
            labels={"failure_age_days": "Failure Age (Days since installation)", "count": "Failed Units"},
        )
        style_figure(fig_age, title="Failure Age Distribution (Failed Units Only)", height=350)
        st.plotly_chart(fig_age, width="stretch")
    else:
        st.info("No failure events in selection.")

with c4:
    trend = monthly_failure_trend(f_filt, date_col="failure_date")
    if not trend.empty:
        fig_trend = px.line(
            trend,
            x="month",
            y="failure_count",
            markers=True,
            color_discrete_sequence=[tokens["navy_2"]],
            labels={"month": "Failure Month", "failure_count": "Failure Events"},
        )
        style_figure(fig_trend, title="Monthly Failure Events Trend (by Failure Date)", height=350)
        st.plotly_chart(fig_trend, width="stretch")
    else:
        st.info("No monthly trend data in selection.")

# Product specification & detail card
st.markdown('<div class="ve-section">Product Specification & Reliability Detail</div>', unsafe_allow_html=True)
selected_prod = st.selectbox("Select product to inspect", options=prod_rel["product_id"].tolist())
row = prod_rel[prod_rel["product_id"] == selected_prod].iloc[0]
spec_cols = st.columns(5)
spec_cols[0].metric("Product / Model", f"{row['product_id']} ({row['product_model']})")
spec_cols[1].metric("Ratings", f"{int(row['rated_current_A'])} A / {int(row['rated_voltage_V'])} V")
spec_cols[2].metric("Breaking Cap. / Warranty", f"{int(row['breaking_capacity_kA'])} kA / {int(row['warranty_months'])} mo")
spec_cols[3].metric("Units / Failures", f"{int(row['total_units']):,} / {int(row['failed_units']):,}")
spec_cols[4].metric("Raw % / Rate", f"{row['raw_failure_pct']:.2f}% / {row['failures_per_1000_unit_years']:.2f}")

# Batch quality analysis with configurable small-sample threshold
st.markdown('<div class="ve-section">Batch-Level Reliability & Small-Sample Flag</div>', unsafe_allow_html=True)
threshold = st.slider(
    "Small-batch warning threshold (registered units)",
    min_value=10,
    max_value=100,
    value=SMALL_BATCH_THRESHOLD,
    step=5,
)
batches = reliability_by_batch(u_filt, f_filt, small_batch_threshold=threshold)
batches["sample_note"] = batches["is_small_batch"].map(
    {True: "Small sample — interpret cautiously", False: "Adequate sample"}
)
small_cnt = int(batches["is_small_batch"].sum())
if small_cnt > 0:
    st.warning(
        f"{small_cnt:,} of {len(batches):,} batches have fewer than {threshold} registered units. "
        "Small sample — interpret cautiously. Small sample size alone does not indicate a defective batch."
    )

render_table(
    batches[
        [
            "batch_id",
            "product_id",
            "region",
            "total_units",
            "failed_units",
            "raw_failure_pct",
            "failures_per_1000_unit_years",
            "batch_risk_multiplier",
            "sample_note",
        ]
    ],
    height=320,
)
render_download_csv(batches, label="Download Batch Reliability (CSV)", filename="voltedge_batch_reliability.csv", key="rel_dl_batch")

with st.expander("Failure Age Summary Table (Failed Units Only)"):
    render_table(failure_age_summary(f_filt))

render_footer()
