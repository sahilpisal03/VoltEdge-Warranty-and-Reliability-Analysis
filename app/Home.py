"""VoltEdge — Reliability Intelligence Platform: Executive Overview (Landing Page)."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import plotly.express as px
import streamlit as st

from app.components.branding import apply_page_setup, render_footer
from app.components.charts import style_figure
from app.components.theme import get_family_colors, get_tokens
from app.components.data_access import get_tables
from app.components.kpi_cards import fmt_num, fmt_pct, render_kpi_row
from app.components.sidebar import render_sidebar
from app.components.tables import render_download_csv
from app.config.settings import ANALYSIS_CUTOFF, PALETTE
from app.services.insight_generator import format_inr, generate_executive_insights
from app.services.reliability_metrics import (
    failure_mode_summary,
    reliability_by_batch,
    reliability_by_family,
    reliability_by_product,
    reliability_by_region,
    summarize_reliability,
)
from app.services.warranty_metrics import claims_by_product, summarize_warranty

st.set_page_config(
    page_title="VoltEdge | Reliability Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

render_sidebar()
apply_page_setup(
    "Executive Overview",
    "Portfolio summary of product reliability, failure patterns, and warranty performance across MCB and MCCB lines.",
)

tables = get_tables()
units, failures, claims = tables["units"], tables["failures"], tables["claims"]
products, failure_modes = tables["products"], tables["failure_modes"]

rel_summary = summarize_reliability(units, failures)
prod_rel = reliability_by_product(units, failures, products)
fam_rel = reliability_by_family(units, failures)
reg_rel = reliability_by_region(units, failures)
batch_rel = reliability_by_batch(units, failures)
mode_df = failure_mode_summary(failures, failure_modes)
war_summary = summarize_warranty(claims, failed_unit_count=int(rel_summary["failed_units"]))
prod_claims = claims_by_product(claims)

# Headline KPIs
render_kpi_row(
    [
        {
            "label": "Registered Units",
            "value": f"{int(rel_summary['total_units']):,}",
            "subtext": "Unique unit_id in unit_registry",
        },
        {
            "label": "Recorded Failures",
            "value": f"{int(rel_summary['failed_units']):,}",
            "subtext": "Unique failed unit_id events",
            "tone": "warning",
        },
        {
            "label": "Raw Failure Proportion",
            "value": fmt_pct(float(rel_summary["raw_failure_pct"])),
            "subtext": "Descriptive: failed / registered (not rate)",
            "tone": "critical",
        },
        {
            "label": "Exposure-Adjusted Rate",
            "value": f"{fmt_num(float(rel_summary['failures_per_1000_unit_years']))}",
            "subtext": f"Failures / 1,000 unit-yrs ({rel_summary['exposure_unit_years']:,.0f} u-y)",
            "tone": "accent",
        },
        {
            "label": "Warranty Claims",
            "value": f"{int(war_summary['total_claims']):,}",
            "subtext": f"Approval rate: {fmt_pct(float(war_summary['approval_rate_pct']))}",
            "tone": "positive",
        },
        {
            "label": "Total Warranty Cost",
            "value": format_inr(float(war_summary["total_warranty_cost"])),
            "subtext": "Sum over unique claim_id (INR)",
        },
    ]
)

st.markdown(
    f'<div class="ve-note"><strong>Important distinction:</strong> Raw failure proportion '
    f'({fmt_pct(float(rel_summary["raw_failure_pct"]))}) ignores how long each unit was observed, whereas '
    f'exposure-adjusted rate ({fmt_num(float(rel_summary["failures_per_1000_unit_years"]))} per 1,000 unit-years) '
    f'accounts for observation time up to warranty expiry or cutoff ({ANALYSIS_CUTOFF.strftime("%d %b %Y")}).</div>',
    unsafe_allow_html=True,
)

fam_colors = get_family_colors()
tokens = get_tokens()

# Row 1: Product reliability + MCB vs MCCB
c1, c2 = st.columns([3, 2])
with c1:
    fig_prod = px.bar(
        prod_rel.sort_values("raw_failure_pct"),
        x="raw_failure_pct",
        y="product_id",
        color="family",
        orientation="h",
        color_discrete_map=fam_colors,
        hover_data={"product_model": True, "total_units": ":,", "failed_units": ":,", "failures_per_1000_unit_years": ":.2f"},
        labels={"raw_failure_pct": "Raw Failure Proportion (%)", "product_id": "", "family": "Family"},
    )
    fig_prod.update_traces(texttemplate="%{x:.2f}%", textposition="outside", cliponaxis=False)
    style_figure(fig_prod, title="Product-Level Raw Failure Proportion", height=360)
    st.plotly_chart(fig_prod, width="stretch")

with c2:
    fig_fam = px.bar(
        fam_rel,
        x="family",
        y="failures_per_1000_unit_years",
        color="family",
        color_discrete_map=fam_colors,
        hover_data={"total_units": ":,", "failed_units": ":,", "raw_failure_pct": ":.2f", "exposure_unit_years": ":,.1f"},
        labels={"failures_per_1000_unit_years": "Failures / 1,000 Unit-Years", "family": ""},
    )
    fig_fam.update_traces(texttemplate="%{y:.2f}", textposition="outside", cliponaxis=False)
    style_figure(fig_fam, title="MCB vs MCCB: Exposure-Adjusted Rate", height=360)
    st.plotly_chart(fig_fam, width="stretch")

# Row 2: Region + Failure modes + Warranty cost
r1, r2, r3 = st.columns(3)
with r1:
    fig_reg = px.bar(
        reg_rel.sort_values("raw_failure_pct", ascending=False),
        x="region",
        y="raw_failure_pct",
        color_discrete_sequence=[tokens["navy_2"]],
        hover_data={"total_units": ":,", "failed_units": ":,"},
        labels={"raw_failure_pct": "Raw Failure Proportion (%)", "region": ""},
    )
    fig_reg.update_traces(texttemplate="%{y:.2f}%", textposition="outside", cliponaxis=False)
    style_figure(fig_reg, title="Regional Raw Failure Proportion", height=340)
    st.plotly_chart(fig_reg, width="stretch")

with r2:
    fig_mode = px.bar(
        mode_df.sort_values("failure_count"),
        x="failure_count",
        y="failure_mode",
        orientation="h",
        color_discrete_sequence=[tokens["teal_bright"]],
        hover_data={"failure_share_pct": ":.1f"},
        labels={"failure_count": "Failure Events", "failure_mode": ""},
    )
    fig_mode.update_traces(texttemplate="%{x:,}", textposition="outside", cliponaxis=False)
    style_figure(fig_mode, title="Recorded Failure Modes", height=340)
    st.plotly_chart(fig_mode, width="stretch")

with r3:
    fig_cost = px.bar(
        prod_claims.sort_values("total_warranty_cost"),
        x="total_warranty_cost",
        y="product_id",
        color="family",
        orientation="h",
        color_discrete_map=fam_colors,
        hover_data={"total_claims": ":,", "approved_claims": ":,"},
        labels={"total_warranty_cost": "Warranty Cost (INR)", "product_id": ""},
    )
    style_figure(fig_cost, title="Warranty Cost by Product (INR)", height=340)
    st.plotly_chart(fig_cost, width="stretch")

# Dynamic insights
st.markdown('<div class="ve-section">Key Data-Driven Insights</div>', unsafe_allow_html=True)
insights = generate_executive_insights(
    rel_summary=rel_summary,
    product_rel=prod_rel,
    family_rel=fam_rel,
    region_rel=reg_rel,
    mode_summary=mode_df,
    warranty_summary=war_summary,
    product_claims=prod_claims,
    batch_rel=batch_rel,
)
items_html = "".join(f"<li>{line}</li>" for line in insights)
st.markdown(f'<div class="ve-insight-box"><ul>{items_html}</ul></div>', unsafe_allow_html=True)

# Summary & exports
with st.expander("Metric Definitions, Dataset Overview & Summary Export"):
    st.markdown(
        f"""
        - **Dataset:** 6 electrical breaker models (`VE-MCB-016`–`VE-MCCB-400`) across 2 families (MCB 24-mo warranty, MCCB 36-mo warranty) and 4 regions.
        - **Analysis Cutoff:** `{ANALYSIS_CUTOFF.strftime('%d %b %Y')}`.
        - **Raw Failure Proportion:** `unique failed unit_id / unique registered unit_id × 100`.
        - **Exposure-Adjusted Rate:** `1,000 × observed failures / (sum of exposure_days / 365.25)`.
        - **Warranty Claim Rate:** `unique claimed unit_id / unique failed unit_id × 100` ({fmt_pct(float(war_summary['claim_rate_pct']))}).
        - **Disclosure:** All records are synthetic and generated solely for portfolio demonstration. Statistical patterns do not imply proven field root causes.
        """
    )
    render_download_csv(
        prod_rel,
        label="Download Product Reliability Summary (CSV)",
        filename="voltedge_product_reliability_summary.csv",
        key="exec_dl_prod",
    )

render_footer()
