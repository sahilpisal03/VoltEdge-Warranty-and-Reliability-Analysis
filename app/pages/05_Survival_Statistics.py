"""VoltEdge — Page 5: Survival & Statistical Reliability Analysis."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.components.branding import apply_page_setup, render_footer
from app.components.charts import style_figure
from app.components.theme import get_family_colors, get_tokens
from app.components.data_access import (
    get_km_bundle,
    get_km_reconciliation,
    get_parametric_bundle,
    get_tables,
)
from app.components.kpi_cards import render_kpi_row
from app.components.sidebar import render_sidebar
from app.components.tables import render_download_csv, render_table
from app.config.settings import COMMON_HORIZON_DAYS, PALETTE

st.set_page_config(page_title="VoltEdge | Survival & Statistics", page_icon="⚡", layout="wide")
render_sidebar()
apply_page_setup(
    "Survival & Statistical Analysis",
    "Kaplan–Meier right-censored survival estimation and within-family parametric distribution comparison.",
)

tables = get_tables()
units = tables["units"]

with st.expander("Survival Curve Controls", expanded=True):
    c1, c2, c3 = st.columns(3)
    show_curves = c1.multiselect(
        "Curves to display",
        options=["Overall", "MCB", "MCCB"],
        default=["Overall", "MCB", "MCCB"],
    )
    sel_regions = c2.multiselect("Region filter", options=sorted(units["region"].unique()), placeholder="All regions")
    show_ci = c3.checkbox("Show 95% confidence bands", value=False)

bundle = get_km_bundle(
    families=(),
    products=(),
    regions=tuple(sel_regions),
    method="python",
    horizon_days=COMMON_HORIZON_DAYS,
)
km_map = bundle["km"]
overall_res = km_map["Overall"]
ov_ck = overall_res["checkpoints"].set_index("day") if not overall_res["checkpoints"].empty else None

render_kpi_row(
    [
        {"label": "Units Analyzed", "value": f"{overall_res['n_units']:,}", "subtext": "Right-censored survival dataset"},
        {"label": "Observed Failures", "value": f"{overall_res['n_events']:,}", "subtext": f"Censored: {overall_res['n_censored']:,}", "tone": "warning"},
        {"label": "Day 365 Survival", "value": f"{ov_ck.loc[365, 'survival_pct']:.4f}%" if ov_ck is not None else "N/A", "subtext": "Overall KM estimate", "tone": "accent"},
        {"label": "Day 720 Survival", "value": f"{ov_ck.loc[720, 'survival_pct']:.4f}%" if ov_ck is not None else "N/A", "subtext": "Python primary censoring", "tone": "positive"},
    ]
)

fam_colors = get_family_colors()
tokens = get_tokens()

# Interactive Kaplan-Meier curve
fig_km = go.Figure()
color_lookup = {"Overall": tokens["navy"], "MCB": fam_colors["MCB"], "MCCB": fam_colors["MCCB"]}
checkpoint_frames = []

for name in show_curves:
    res = km_map.get(name)
    if res is None or res["curve"].empty:
        continue
    curve = res["curve"]
    curve_plot = curve[curve["day"] <= COMMON_HORIZON_DAYS]
    col = color_lookup[name]
    fig_km.add_trace(
        go.Scatter(
            x=curve_plot["day"],
            y=curve_plot["survival_pct"],
            mode="lines",
            name=name,
            line=dict(color=col, width=2.5, shape="hv"),
            hovertemplate=f"<b>{name}</b><br>Day: %{{x:.0f}}<br>Survival: %{{y:.4f}}%<extra></extra>",
        )
    )
    if show_ci:
        fig_km.add_trace(
            go.Scatter(
                x=curve_plot["day"],
                y=curve_plot["ci_upper_pct"],
                mode="lines",
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig_km.add_trace(
            go.Scatter(
                x=curve_plot["day"],
                y=curve_plot["ci_lower_pct"],
                mode="lines",
                fill="tonexty",
                fillcolor="rgba(22, 184, 166, 0.12)" if name == "MCCB" else "rgba(31, 69, 101, 0.10)",
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip",
            )
        )
    checkpoint_frames.append(res["checkpoints"])

fig_km.update_layout(
    xaxis_title="Days Since Installation (Common 720-Day View)",
    yaxis_title="Estimated Survival Probability (%)",
    yaxis_range=[94.5, 100.2],
)
style_figure(fig_km, title="Kaplan–Meier Survival Curves (Python Primary Censoring)", height=400)
st.plotly_chart(fig_km, width="stretch")

st.markdown(
    '<div class="ve-note"><strong>How to read this chart:</strong> '
    '<code>S(t) = S(previous) × (1 − failures at t / units at risk at t)</code>. '
    'Non-failed units leave the risk set when observation ends (<em>right censoring</em>) and are not counted as failures. '
    'Median survival is reported as <code>inf</code> because survival stayed above 50% throughout the observation period — '
    'this does <strong>not</strong> mean infinite product life.</div>',
    unsafe_allow_html=True,
)

# Checkpoint table
st.markdown('<div class="ve-section">Survival Checkpoints & Units at Risk</div>', unsafe_allow_html=True)
if checkpoint_frames:
    ck_all = pd.concat(checkpoint_frames, ignore_index=True)
    render_table(ck_all)
    render_download_csv(
        ck_all,
        label="Download Kaplan–Meier Checkpoints (CSV)",
        filename="voltedge_km_checkpoints.csv",
        key="surv_dl_km",
    )

# SQL vs Python Reconciliation
st.markdown('<div class="ve-section">Methodology Disclosure: Python vs SQL Day-720 Reconciliation</div>', unsafe_allow_html=True)
with st.expander("View Python (Primary) vs SQL (Reference) Day-720 Comparison", expanded=True):
    st.markdown(
        "The **primary Python methodology** censors non-failed units at `min(warranty_end_date, 2026-12-31)`. "
        "The earlier **SQL reference** (`10_sql_reliability_analysis.sql`) caps follow-up at `min(720, cutoff − install_date)` "
        "without applying `warranty_end_date` censoring. Because MCB units carry a 24-month warranty from shipment, "
        "9,544 MCB units reach warranty expiry slightly before Day 720, shrinking the Python MCB risk set. "
        "This is a **methodological difference**, not a calculation error — neither value is averaged or hidden."
    )
    render_table(get_km_reconciliation())

# Parametric comparison (full portfolio, within-family ONLY)
st.markdown('<div class="ve-section">Parametric Distribution Comparison (Full Portfolio, Within-Family Only)</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="ve-note"><strong>Important:</strong> AIC values are comparable <strong>only within the same product family</strong>. '
    'Do not compare MCB AIC directly against MCCB AIC. Both families are heavily right-censored (~97%), so '
    'fitted Weibull scale (<code>η</code>) and median survival are long-term extrapolations and must <strong>not</strong> be treated as realistic product lifetimes.</div>',
    unsafe_allow_html=True,
)
param_bundle = get_parametric_bundle()
p1, p2 = st.columns(2)
for col, fam in zip((p1, p2), ("MCB", "MCCB")):
    with col:
        st.markdown(f"**{fam} Family — Model Fit (720-Day Common Horizon)**")
        pdf = param_bundle[fam]
        render_table(pdf[["distribution", "aic", "delta_aic", "aic_rank", "param_summary"]])
        fig_aic = go.Figure(
            go.Bar(
                x=pdf["distribution"],
                y=pdf["delta_aic"],
                marker_color=[tokens["teal_bright"] if r == 1 else tokens["navy_2"] for r in pdf["aic_rank"]],
                text=[f"Δ{v:.2f}" for v in pdf["delta_aic"]],
                textposition="outside",
                cliponaxis=False,
            )
        )
        fig_aic.update_layout(yaxis_title="ΔAIC (lower is better)", xaxis_title="")
        style_figure(fig_aic, title=f"{fam}: ΔAIC Relative to Best Model", height=300)
        st.plotly_chart(fig_aic, width="stretch")

st.markdown(
    """
    <div class="ve-insight-box">
      <ul>
        <li><strong>Constant vs changing hazard:</strong> Exponential achieved the lowest AIC in both families by a small margin (ΔAIC &lt; 2 vs Weibull), and both Weibull shape (<code>β</code>) 95% confidence intervals include <code>1.0</code>. There is insufficient statistical evidence to claim an increasing or decreasing hazard trend.</li>
        <li><strong>Scope limitation:</strong> These findings are statistical descriptions of synthetic warranty data, not confirmed physical failure mechanisms.</li>
      </ul>
    </div>
    """,
    unsafe_allow_html=True,
)

render_footer()
