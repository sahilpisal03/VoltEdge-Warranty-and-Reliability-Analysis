"""VoltEdge — Page 3: Failure & Quality Analysis."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.branding import apply_page_setup, render_footer
from app.components.charts import style_figure
from app.components.theme import get_family_colors, get_tokens
from app.components.data_access import get_tables
from app.components.filters import render_unit_filters
from app.components.kpi_cards import render_kpi_row
from app.components.sidebar import render_sidebar
from app.components.tables import render_download_csv, render_table
from app.config.settings import PALETTE, SMALL_BATCH_THRESHOLD
from app.services.reliability_metrics import (
    apply_unit_filters,
    failure_mode_summary,
    reliability_by_batch,
    reliability_by_region_family,
)

st.set_page_config(page_title="VoltEdge | Failure & Quality", page_icon="⚡", layout="wide")
render_sidebar()
apply_page_setup(
    "Failure & Quality Analysis",
    "Explore recorded failure modes, product × failure-mode concentration, regional patterns, and source FMEA reference ratings.",
)

tables = get_tables()
units, failures, failure_modes = tables["units"], tables["failures"], tables["failure_modes"]

flt = render_unit_filters(
    units,
    failures,
    key_prefix="qual",
    include_failure_mode=True,
    include_date_range=False,
)
u_filt, f_filt = apply_unit_filters(
    units,
    failures,
    families=flt["families"],
    products=flt["products"],
    regions=flt["regions"],
    failure_modes=flt["failure_modes"],
)

mode_df = failure_mode_summary(f_filt, failure_modes)
top_mode_name = str(mode_df.iloc[0]["failure_mode"]) if not mode_df.empty else "N/A"
top_mode_cnt = int(mode_df.iloc[0]["failure_count"]) if not mode_df.empty else 0

top_rpn_row = failure_modes.sort_values("RPN", ascending=False).iloc[0]

render_kpi_row(
    [
        {"label": "Failure Events", "value": f"{int(f_filt['unit_id'].nunique()):,}", "subtext": f"Denominator: {int(u_filt['unit_id'].nunique()):,} registered units", "tone": "warning"},
        {"label": "Distinct Failure Modes", "value": f"{len(mode_df)}", "subtext": "In filtered selection"},
        {"label": "Most Frequent Mode", "value": top_mode_name, "subtext": f"{top_mode_cnt:,} recorded events", "tone": "accent", "wrap_value": True},
        {"label": "Highest Reference RPN", "value": f"{int(top_rpn_row['RPN'])}", "subtext": f"{top_rpn_row['failure_mode']} (source CSV)", "tone": "critical"},
    ]
)

if f_filt.empty:
    st.info("No failure events match the current filters.")
    render_footer()
    st.stop()

fam_colors = get_family_colors()
tokens = get_tokens()

# Failure mode bar + Product x Mode heatmap
c1, c2 = st.columns([2, 3])
with c1:
    fig_mode = px.bar(
        mode_df.sort_values("failure_count"),
        x="failure_count",
        y="failure_mode",
        orientation="h",
        color_discrete_sequence=[tokens["navy_2"]],
        hover_data={"failure_share_pct": ":.1f"},
        labels={"failure_count": "Recorded Failure Events", "failure_mode": ""},
    )
    fig_mode.update_traces(texttemplate="%{x:,}", textposition="outside", cliponaxis=False)
    style_figure(fig_mode, title="Recorded Failure Mode Frequency", height=380)
    st.plotly_chart(fig_mode, width="stretch")

with c2:
    matrix = pd.crosstab(f_filt["failure_mode"], f_filt["product_id"])
    fig_hm = px.imshow(
        matrix,
        text_auto=True,
        aspect="auto",
        color_continuous_scale=[tokens["heatmap_low"], tokens["heatmap_mid"], tokens["heatmap_high"]],
        labels={"x": "Product", "y": "", "color": "Events"},
    )
    style_figure(fig_hm, title="Product × Failure Mode Concentration (Event Counts)", height=380, show_legend=False)
    st.plotly_chart(fig_hm, width="stretch")

# Region x Family + Failure mode by product stacked bar
c3, c4 = st.columns(2)
with c3:
    reg_fam = reliability_by_region_family(u_filt, f_filt)
    fig_rf = px.bar(
        reg_fam,
        x="region",
        y="raw_failure_pct",
        color="family",
        barmode="group",
        color_discrete_map=fam_colors,
        hover_data={"total_units": ":,", "failed_units": ":,"},
        labels={"raw_failure_pct": "Raw Failure Proportion (%)", "region": "", "family": "Family"},
    )
    style_figure(fig_rf, title="Regional Raw Failure Proportion by Family", height=350)
    st.plotly_chart(fig_rf, width="stretch")

with c4:
    fig_age_m = px.box(
        f_filt,
        x="failure_age_days",
        y="failure_mode",
        color="family",
        color_discrete_map=fam_colors,
        labels={"failure_age_days": "Failure Age (Days)", "failure_mode": ""},
    )
    style_figure(fig_age_m, title="Failure Age by Failure Mode (Failed Units Only)", height=350)
    st.plotly_chart(fig_age_m, width="stretch")

# Reference FMEA section (source data only — explicitly disclosed)
st.markdown('<div class="ve-section">Reference FMEA Assessment (from source CSV)</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="ve-note">The Severity, Occurrence, Detection, and RPN values below are read directly from '
    '<code>data/raw/failure_mode_master.csv</code> (fictional reference ratings). '
    'Listed <em>potential causes</em> are engineering reference hypotheses, <strong>not</strong> proven field root causes. '
    'Formal FMEA updates require documented team engineering assessment.</div>',
    unsafe_allow_html=True,
)
fc1, fc2 = st.columns([3, 2])
with fc1:
    fmea_cols = ["failure_mode", "component", "potential_cause", "severity", "occurrence", "detection", "RPN", "RPN_Rank", "failure_count"]
    avail = [c for c in fmea_cols if c in mode_df.columns]
    render_table(mode_df[avail].sort_values("RPN_Rank") if "RPN_Rank" in avail else mode_df[avail])
with fc2:
    if "RPN" in mode_df.columns:
        fig_rpn = px.bar(
            mode_df.sort_values("RPN"),
            x="RPN",
            y="failure_mode",
            orientation="h",
            color_discrete_sequence=[tokens["warning_bar"]],
            labels={"RPN": "Reference RPN (S × O × D)", "failure_mode": ""},
        )
        fig_rpn.update_traces(texttemplate="%{x}", textposition="outside", cliponaxis=False)
        style_figure(fig_rpn, title="Reference RPN Ranking (Source CSV)", height=320)
        st.plotly_chart(fig_rpn, width="stretch")

render_download_csv(mode_df, label="Download Failure Mode & FMEA Table (CSV)", filename="voltedge_failure_modes.csv", key="qual_dl_modes")

with st.expander("Batch-Level Failure Concentration (Top 25 by Failed Units)"):
    batches = reliability_by_batch(u_filt, f_filt, small_batch_threshold=SMALL_BATCH_THRESHOLD)
    render_table(batches.sort_values("failed_units", ascending=False).head(25))

render_footer()
