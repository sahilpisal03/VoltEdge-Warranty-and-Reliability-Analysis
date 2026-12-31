"""Reusable dataframe rendering and CSV export helpers."""

import pandas as pd
import streamlit as st


def render_download_csv(df: pd.DataFrame, *, label: str, filename: str, key: str) -> None:
    """Offer CSV download only when the DataFrame has rows."""
    if df.empty:
        return
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(label=label, data=csv_bytes, file_name=filename, mime="text/csv", key=key)


def render_table(df: pd.DataFrame, *, height: int | None = None, hide_index: bool = True) -> None:
    """Render a consistent full-width dataframe with empty-state handling."""
    if df.empty:
        st.info("No records match the current selection.")
        return
    kwargs = {"width": "stretch", "hide_index": hide_index}
    if height is not None:
        kwargs["height"] = height
    st.dataframe(df, **kwargs)
