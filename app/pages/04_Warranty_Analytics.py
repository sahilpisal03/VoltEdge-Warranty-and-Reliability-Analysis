"""VoltEdge — Page 4: Warranty Analytics."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import plotly.express as px
import streamlit as st

from app.components.branding import apply_page_setup, render_footer
from app.components.charts import style_figure
from app.components.theme import get_family_colors, get_status_colors, get_tokens
from app.components.data_access import get_tables
from app.components.kpi_cards import fmt_num, fmt_pct, render_kpi_row
from app.components.sidebar import render_sidebar
from app.components.tables import render_download_csv, render_table
from app.config.settings import PALETTE
from app.services.insight_generator import format_inr
from app.services.warranty_metrics import (
    apply_claim_filters,
    claims_by_failure_mode,
    claims_by_product,
    claims_by_region,
    claims_by_status,
    monthly_warranty_cost_trend,
    rejection_reason_summary,
    summarize_warranty,
)

st.set_page_config(page_title="VoltEdge | Warranty Analytics", page_icon="⚡", layout="wide")
render_sidebar()
apply_page_setup(
    "Warranty Analytics",
    "Analyze warranty claim volume, approval and rejection patterns, financial exposure (INR), and resolution times.",
)

tables = get_tables()
claims = tables["claims"]
total_registered_units = int(tables["units"]["unit_id"].nunique())

with st.expander("Filters", expanded=True):
    c_f = st.columns(4)
    sel_fam = c_f[0].multiselect("Product family", sorted(claims["family"].unique()), key="war_fam", placeholder="All families")
    sel_prod = c_f[1].multiselect("Product", sorted(claims["product_id"].unique()), key="war_prod", placeholder="All products")
    sel_reg = c_f[2].multiselect("Region", sorted(claims["region"].unique()), key="war_reg", placeholder="All regions")
    sel_status = c_f[3].multiselect("Claim status", sorted(claims["claim_status"].unique()), key="war_status", placeholder="All statuses")
    min_d = claims["claim_date"].min().date()
    max_d = claims["claim_date"].max().date()
    c_f2 = st.columns([3, 1])
    picked_dates = c_f2[0].date_input("Claim date range", value=(min_d, max_d), min_value=min_d, max_value=max_d, key="war_dates")
    if c_f2[1].button("Reset Filters", key="war_reset", width="stretch"):
        for k in ("war_fam", "war_prod", "war_reg", "war_status", "war_dates"):
            st.session_state.pop(k, None)
        st.rerun()

date_rng = picked_dates if isinstance(picked_dates, tuple) and len(picked_dates) == 2 else None
c_filt = apply_claim_filters(
    claims,
    families=sel_fam or None,
    products=sel_prod or None,
    regions=sel_reg or None,
    claim_statuses=sel_status or None,
    claim_date_range=date_rng,
)

st.markdown(
    f'<div class="ve-filter-note">Note: Claim filters apply strictly to warranty claim records '
    f'({len(c_filt):,} shown) and do not modify the registered-unit reliability denominator ({total_registered_units:,} units).</div>',
    unsafe_allow_html=True,
)

w = summarize_warranty(c_filt)
render_kpi_row(
    [
        {"label": "Total Claims", "value": f"{int(w['total_claims']):,}", "subtext": "Unique claim_id records"},
        {"label": "Approved", "value": f"{int(w['approved_claims']):,}", "subtext": format_inr(float(w["approved_warranty_cost"])), "tone": "positive"},
        {"label": "Rejected", "value": f"{int(w['rejected_claims']):,}", "subtext": format_inr(float(w["rejected_warranty_cost"])), "tone": "critical"},
        {"label": "Approval Rate", "value": fmt_pct(float(w["approval_rate_pct"])), "subtext": f"Rejection: {fmt_pct(float(w['rejection_rate_pct']))}", "tone": "accent"},
        {"label": "Total Warranty Cost", "value": format_inr(float(w["total_warranty_cost"])), "subtext": f"Avg approved: {format_inr(float(w['avg_approved_claim_cost'])) if w['approved_claims'] else 'N/A'}"},
        {"label": "Avg Resolution Days", "value": f"{fmt_num(float(w['avg_resolution_days']), 1)} d", "subtext": f"Median: {fmt_num(float(w['median_resolution_days']), 0)} d"},
    ]
)

if c_filt.empty:
    st.info("No warranty claims match the selected filters.")
    render_footer()
    st.stop()

st.markdown(
    '<div class="ve-note">Pending claims, backlog aging, and SLA compliance metrics are intentionally excluded '
    'because the source dataset does not contain pending-status or SLA target fields.</div>',
    unsafe_allow_html=True,
)

fam_colors = get_family_colors()
status_colors = get_status_colors()
tokens = get_tokens()

# Row 1: Status donut + Warranty cost by product + Cost by region
r1, r2, r3 = st.columns([2, 3, 2])
with r1:
    st_df = claims_by_status(c_filt)
    fig_st = px.pie(
        st_df,
        names="claim_status",
        values="claim_count",
        hole=0.58,
        color="claim_status",
        color_discrete_map=status_colors,
    )
    fig_st.update_traces(textinfo="percent", textposition="inside", hovertemplate="<b>%{label}</b><br>Claims: %{value:,}<br>Share: %{percent}<extra></extra>")
    style_figure(fig_st, title="Approved vs Rejected Claims", height=350, show_legend=True)
    st.plotly_chart(fig_st, width="stretch")

with r2:
    pc_df = claims_by_product(c_filt)
    fig_pc = px.bar(
        pc_df.sort_values("total_warranty_cost"),
        x="total_warranty_cost",
        y="product_id",
        color="family",
        orientation="h",
        color_discrete_map=fam_colors,
        hover_data={"total_claims": ":,", "avg_resolution_days": ":.1f"},
        labels={"total_warranty_cost": "Warranty Cost (INR)", "product_id": ""},
    )
    style_figure(fig_pc, title="Warranty Cost by Product (INR)", height=350)
    st.plotly_chart(fig_pc, width="stretch")

with r3:
    rc_df = claims_by_region(c_filt)
    fig_rc = px.bar(
        rc_df.sort_values("total_warranty_cost", ascending=False),
        x="region",
        y="total_warranty_cost",
        color_discrete_sequence=[tokens["navy_2"]],
        hover_data={"total_claims": ":,"},
        labels={"total_warranty_cost": "Cost (INR)", "region": ""},
    )
    style_figure(fig_rc, title="Warranty Cost by Region", height=350)
    st.plotly_chart(fig_rc, width="stretch")

# Row 2: Rejection reasons + Resolution time + Cost by mode
r4, r5, r6 = st.columns(3)
with r4:
    rej_df = rejection_reason_summary(c_filt)
    if not rej_df.empty:
        fig_rej = px.bar(
            rej_df.sort_values("rejected_claims"),
            x="rejected_claims",
            y="rejection_reason",
            orientation="h",
            color_discrete_sequence=[tokens["critical_bar"]],
            hover_data={"rejection_pct": ":.1f", "total_cost": ":,.2f"},
            labels={"rejected_claims": "Rejected Claims", "rejection_reason": ""},
        )
        fig_rej.update_traces(texttemplate="%{x:,}", textposition="outside", cliponaxis=False)
        style_figure(fig_rej, title="Rejection Reasons", height=340)
        st.plotly_chart(fig_rej, width="stretch")
    else:
        st.info("No rejected claims in selection.")

with r5:
    fig_res = px.histogram(
        c_filt,
        x="resolution_days",
        nbins=20,
        color_discrete_sequence=[tokens["teal_bright"]],
        labels={"resolution_days": "Resolution Days", "count": "Claims"},
    )
    style_figure(fig_res, title="Resolution Time Distribution", height=340)
    st.plotly_chart(fig_res, width="stretch")

with r6:
    mc_df = claims_by_failure_mode(c_filt)
    fig_mc = px.bar(
        mc_df.sort_values("total_warranty_cost"),
        x="total_warranty_cost",
        y="failure_mode",
        orientation="h",
        color_discrete_sequence=[tokens["navy_2"]],
        hover_data={"total_claims": ":,"},
        labels={"total_warranty_cost": "Warranty Cost (INR)", "failure_mode": ""},
    )
    style_figure(fig_mc, title="Warranty Cost by Failure Mode", height=340)
    st.plotly_chart(fig_mc, width="stretch")

# Monthly trend
trend = monthly_warranty_cost_trend(c_filt)
if not trend.empty:
    fig_tr = px.bar(
        trend,
        x="month",
        y="total_warranty_cost",
        color_discrete_sequence=[tokens["navy_2"]],
        hover_data={"total_claims": ":,"},
        labels={"month": "Claim Month", "total_warranty_cost": "Warranty Cost (INR)"},
    )
    style_figure(fig_tr, title="Monthly Warranty Cost Trend (by Claim Date)", height=320)
    st.plotly_chart(fig_tr, width="stretch")

# Claim-level table + CSV export
st.markdown('<div class="ve-section">Claim-Level Records</div>', unsafe_allow_html=True)
display_cols = [
    "claim_id",
    "unit_id",
    "product_id",
    "family",
    "region",
    "batch_id",
    "failure_mode",
    "claim_status",
    "rejection_reason",
    "claim_date",
    "resolution_days",
    "warranty_cost",
]
table_df = c_filt[display_cols].sort_values("claim_date", ascending=False).copy()
render_table(table_df, height=340)
render_download_csv(table_df, label="Download Filtered Claims (CSV)", filename="voltedge_warranty_claims_filtered.csv", key="war_dl_csv")

render_footer()
