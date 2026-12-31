"""Reusable scoped filter widgets with reset support and active-filter summary."""

from datetime import date

import pandas as pd
import streamlit as st


def _reset_keys(keys: list[str]) -> None:
    for key in keys:
        if key in st.session_state:
            del st.session_state[key]


def render_unit_filters(
    units: pd.DataFrame,
    failures: pd.DataFrame,
    *,
    key_prefix: str,
    include_failure_mode: bool = False,
    include_date_range: bool = True,
    date_col: str = "installation_date",
) -> dict[str, object]:
    """Render clean inline filters for reliability/quality pages."""
    fam_key = f"{key_prefix}_families"
    prod_key = f"{key_prefix}_products"
    reg_key = f"{key_prefix}_regions"
    date_key = f"{key_prefix}_dates"
    mode_key = f"{key_prefix}_modes"

    all_families = sorted(units["family"].dropna().unique().tolist())
    all_products = sorted(units["product_id"].dropna().unique().tolist())
    all_regions = sorted(units["region"].dropna().unique().tolist())
    all_modes = sorted(failures["failure_mode"].dropna().unique().tolist())

    min_d = pd.to_datetime(units[date_col]).min().date()
    max_d = pd.to_datetime(units[date_col]).max().date()

    keys = [fam_key, prod_key, reg_key]
    if include_date_range:
        keys.append(date_key)
    if include_failure_mode:
        keys.append(mode_key)

    with st.expander("Filters", expanded=True):
        cols = st.columns(4 if include_date_range or include_failure_mode else 3)
        families = cols[0].multiselect("Product family", options=all_families, key=fam_key, placeholder="All families")
        products = cols[1].multiselect("Product", options=all_products, key=prod_key, placeholder="All products")
        regions = cols[2].multiselect("Region", options=all_regions, key=reg_key, placeholder="All regions")

        date_range: tuple[date, date] | None = None
        if include_date_range:
            picked = cols[3].date_input(
                f"{date_col.replace('_', ' ').title()} range",
                value=(min_d, max_d),
                min_value=min_d,
                max_value=max_d,
                key=date_key,
            )
            if isinstance(picked, tuple) and len(picked) == 2:
                date_range = picked

        failure_modes: list[str] = []
        if include_failure_mode:
            target = st.columns([3, 1])[0] if include_date_range else cols[3]
            failure_modes = target.multiselect(
                "Failure mode (filters failures only — keeps registered-unit denominator intact)",
                options=all_modes,
                key=mode_key,
                placeholder="All failure modes",
            )

        btn_col = st.columns([6, 1])[1]
        btn_col.button("Reset Filters", key=f"{key_prefix}_reset", on_click=_reset_keys, args=(keys,), width="stretch")

    active_parts = []
    if families:
        active_parts.append(f"Family: {', '.join(families)}")
    if products:
        active_parts.append(f"Product: {', '.join(products)}")
    if regions:
        active_parts.append(f"Region: {', '.join(regions)}")
    if failure_modes:
        active_parts.append(f"Failure mode: {', '.join(failure_modes)} (events only)")
    if date_range and (date_range[0] != min_d or date_range[1] != max_d):
        active_parts.append(f"{date_col}: {date_range[0]} to {date_range[1]}")

    summary = "Active filters: " + " · ".join(active_parts) if active_parts else "Active filters: None (full dataset)"
    st.markdown(f'<div class="ve-filter-note">{summary}</div>', unsafe_allow_html=True)

    return {
        "families": families or None,
        "products": products or None,
        "regions": regions or None,
        "install_date_range": date_range if date_col == "installation_date" else None,
        "shipment_date_range": date_range if date_col == "shipment_date" else None,
        "failure_modes": failure_modes or None,
    }
