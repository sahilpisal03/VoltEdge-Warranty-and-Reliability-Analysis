"""Reusable equal-height responsive KPI grid component."""

import html
import math

import streamlit as st


def render_kpi_row(cards: list[dict[str, str]]) -> None:
    """Render equal-height KPI cards using a responsive CSS Grid.

    Each card dict supports: ``label``, ``value``, ``subtext``, optional ``tone``
    (``default``, ``accent``, ``positive``, ``warning``, ``critical``), and
    optional ``wrap_value`` (bool, useful for text KPIs like failure-mode names).
    """
    items: list[str] = []
    for card in cards:
        tone = html.escape(card.get("tone", "default"))
        label = html.escape(card["label"])
        value = html.escape(card["value"])
        subtext = html.escape(card.get("subtext", ""))
        wrap_cls = " wrap-ok" if card.get("wrap_value") or len(card["value"]) > 15 else ""
        items.append(
            f'<div class="ve-kpi {tone}">'
            f'<div class="ve-kpi-label">{label}</div>'
            f'<div class="ve-kpi-value{wrap_cls}" title="{value}">{value}</div>'
            f'<div class="ve-kpi-sub">{subtext}</div>'
            f"</div>"
        )
    st.markdown(f'<div class="ve-kpi-grid">{"".join(items)}</div>', unsafe_allow_html=True)


def fmt_pct(value: float, decimals: int = 2) -> str:
    return "N/A" if value is None or math.isnan(value) else f"{value:.{decimals}f}%"


def fmt_num(value: float, decimals: int = 2) -> str:
    return "N/A" if value is None or math.isnan(value) else f"{value:,.{decimals}f}"
