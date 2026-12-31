"""Consistent branded sidebar with live Light/Dark toggle, dataset info, and validation."""

import streamlit as st

from app.components.data_access import get_tables, get_validation_report
from app.components.theme import THEME_STATE_KEY, get_theme_name, render_logo_svg
from app.config.settings import ANALYSIS_CUTOFF


def render_sidebar() -> None:
    """Render shared VoltEdge sidebar brand block, theme switcher, metadata, and QA summary."""
    with st.sidebar:
        # Ensure theme key exists before rendering the radio widget.
        if THEME_STATE_KEY not in st.session_state:
            st.session_state[THEME_STATE_KEY] = "Light"

        theme_name = get_theme_name()
        st.markdown(
            f'<div style="padding: 0.25rem 0 0.5rem 0;">{render_logo_svg(theme_name)}</div>',
            unsafe_allow_html=True,
        )
        st.caption("Warranty & Reliability Analytics for Industrial Electrical Products.")

        st.radio(
            "Appearance",
            options=["Light", "Dark"],
            horizontal=True,
            key=THEME_STATE_KEY,
        )

        st.markdown(
            '<div class="ve-disclaimer"><strong>Synthetic Portfolio Dataset:</strong> '
            "Simulated data only — not actual field or Eaton operational data.</div>",
            unsafe_allow_html=True,
        )

        tables = get_tables()
        report = get_validation_report()
        st.markdown("---")
        st.markdown(
            f"**Dataset Snapshot**  \n"
            f"Units: `{len(tables['units']):,}`  \n"
            f"Failures: `{len(tables['failures']):,}`  \n"
            f"Claims: `{len(tables['claims']):,}`  \n"
            f"Cutoff: `{ANALYSIS_CUTOFF.strftime('%d %b %Y')}`"
        )

        status_label = "PASS" if report.passed else "FAIL"
        with st.expander(f"Data Quality: {status_label} ({report.error_count} err / {report.warning_count} warn)"):
            st.dataframe(report.to_dataframe(), width="stretch", hide_index=True, height=250)
