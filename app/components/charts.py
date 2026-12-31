"""Shared theme-aware Plotly styling and color helpers for VoltEdge."""

import plotly.graph_objects as go

from app.components.theme import get_family_colors, get_status_colors, get_tokens

# Static defaults kept for convenience; prefer get_family_colors() / get_status_colors() inside pages.
FAMILY_COLORS = {"MCB": "#1F4565", "MCCB": "#0D9488"}
STATUS_COLORS = {"Approved": "#16A34A", "Rejected": "#DC5454"}


def style_figure(
    fig: go.Figure,
    *,
    title: str = "",
    height: int = 360,
    show_legend: bool | None = None,
    legend_bottom: bool = True,
) -> go.Figure:
    """Apply consistent high-contrast, non-overlapping Light/Dark styling to any Plotly figure."""
    t = get_tokens()
    n_traces = len(fig.data)
    if show_legend is None:
        # Avoid redundant legends on single-trace bar/line charts unless it is a pie/donut.
        is_pie = any(getattr(tr, "type", "") == "pie" for tr in fig.data)
        show_legend = is_pie or n_traces > 1

    legend_cfg = (
        dict(
            orientation="h",
            yanchor="top",
            y=-0.20,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11.5, color=t["text_body"]),
            title_text="",
        )
        if legend_bottom
        else dict(
            orientation="v",
            yanchor="top",
            y=1.0,
            xanchor="left",
            x=1.02,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11.5, color=t["text_body"]),
            title_text="",
        )
    )

    bottom_margin = 68 if (show_legend and legend_bottom) else 44
    top_margin = 56 if title else 28

    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b>" if title else "",
            font=dict(size=14, color=t["text"], family="Inter, Segoe UI, sans-serif"),
            x=0.01,
            xanchor="left",
            y=0.96,
            yanchor="top",
            pad=dict(b=10),
        ),
        height=height,
        margin=dict(l=18, r=24, t=top_margin, b=bottom_margin),
        paper_bgcolor=t["card"],
        plot_bgcolor=t["card"],
        font=dict(family="Inter, Segoe UI, sans-serif", color=t["text_body"], size=12),
        showlegend=show_legend,
        legend=legend_cfg,
        hoverlabel=dict(
            bgcolor=t["hover_bg"],
            bordercolor=t["border"],
            font=dict(color=t["hover_text"], size=12),
        ),
        xaxis=dict(
            gridcolor=t["grid"],
            zerolinecolor=t["zeroline"],
            tickfont=dict(color=t["muted"], size=11),
            title_font=dict(color=t["text_body"], size=12),
            automargin=True,
        ),
        yaxis=dict(
            gridcolor=t["grid"],
            zerolinecolor=t["zeroline"],
            tickfont=dict(color=t["muted"], size=11),
            title_font=dict(color=t["text_body"], size=12),
            automargin=True,
        ),
    )

    # Ensure bar outside labels / pie labels remain crisp in both Light and Dark themes.
    for trace in fig.data:
        ttype = getattr(trace, "type", "")
        if ttype == "bar" and getattr(trace, "textposition", None) == "outside":
            trace.textfont = dict(color=t["text"], size=11)
        elif ttype == "pie":
            trace.textfont = dict(size=12, color="#FFFFFF")

    return fig
