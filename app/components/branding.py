"""Branding, theme CSS injection, page headers, and footer helpers."""

import html

import streamlit as st

from app.components.theme import build_theme_css, get_tokens
from app.config.settings import ANALYSIS_CUTOFF


def apply_page_setup(title: str, subtitle: str) -> None:
    """Inject active theme CSS and render a consistent header with synthetic badge."""
    tokens = get_tokens()
    st.markdown(build_theme_css(tokens), unsafe_allow_html=True)

    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    cutoff_txt = ANALYSIS_CUTOFF.strftime("%d %b %Y")

    st.markdown(
        f"""
        <div class="ve-header">
          <div>
            <h1 class="ve-title">{safe_title}</h1>
            <p class="ve-subtitle">{safe_subtitle}</p>
          </div>
          <span class="ve-badge">Synthetic Portfolio Dataset · Cutoff {cutoff_txt}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render standard VoltEdge disclosure footer."""
    st.markdown(
        f"""
        <div class="ve-footer">
          <span><strong>VoltEdge</strong> | Reliability Intelligence Platform | Synthetic Portfolio Dataset | 2026</span>
          <span>Observation Cutoff: {ANALYSIS_CUTOFF.strftime('%d %b %Y')} · Not actual Eaton operational data</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
