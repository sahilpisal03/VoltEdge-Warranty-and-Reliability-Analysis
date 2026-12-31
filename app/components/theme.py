"""Centralized light/dark theme design tokens and CSS generator for VoltEdge."""

import streamlit as st

THEME_STATE_KEY = "ve_theme"

LIGHT_TOKENS: dict[str, str] = {
    "name": "Light",
    "bg": "#F4F6F9",
    "sidebar_bg": "#FFFFFF",
    "card": "#FFFFFF",
    "surface_alt": "#F1F5F9",
    "border": "#CBD5E1",
    "border_subtle": "#E2E8F0",
    "text": "#0F172A",
    "text_body": "#1E293B",
    "muted": "#475569",
    "navy": "#142B45",
    "navy_2": "#1F4565",
    "teal": "#0D9488",
    "teal_bright": "#16B8A6",
    "positive": "#15803D",
    "warning": "#B45309",
    "warning_bar": "#E9A23B",
    "critical": "#B91C1C",
    "critical_bar": "#DC5454",
    "badge_bg": "#E6F4F2",
    "badge_border": "#99D8CF",
    "badge_text": "#115E59",
    "grid": "#E2E8F0",
    "zeroline": "#94A3B8",
    "hover_bg": "#0F172A",
    "hover_text": "#F8FAFC",
    "nav_hover": "#EEF2F6",
    "nav_active_bg": "#E6F4F2",
    "nav_active_text": "#0F2A43",
    "disclaimer_bg": "#FEF3C7",
    "disclaimer_border": "#D97706",
    "disclaimer_text": "#78350F",
    "shadow": "0 1px 3px rgba(15, 23, 42, 0.06)",
    "logo_body": "#142B45",
    "logo_tab": "#1F4565",
    "logo_hole": "#F4F6F9",
    "logo_word": "#142B45",
    "logo_sub": "#475569",
    "mcb": "#1F4565",
    "mccb": "#0D9488",
    "approved": "#16A34A",
    "rejected": "#DC5454",
    "heatmap_low": "#E8F1F5",
    "heatmap_mid": "#1F4565",
    "heatmap_high": "#0F2236",
}

DARK_TOKENS: dict[str, str] = {
    "name": "Dark",
    "bg": "#0B1220",
    "sidebar_bg": "#111A2C",
    "card": "#162033",
    "surface_alt": "#1D2940",
    "border": "#334155",
    "border_subtle": "#243249",
    "text": "#F1F5F9",
    "text_body": "#E2E8F0",
    "muted": "#CBD5E1",
    "navy": "#E2E8F0",
    "navy_2": "#60A5FA",
    "teal": "#2DD4BF",
    "teal_bright": "#2DD4BF",
    "positive": "#4ADE80",
    "warning": "#FBBF24",
    "warning_bar": "#F59E0B",
    "critical": "#F87171",
    "critical_bar": "#EF4444",
    "badge_bg": "#13333A",
    "badge_border": "#2DD4BF",
    "badge_text": "#99F6E4",
    "grid": "#243249",
    "zeroline": "#475569",
    "hover_bg": "#0B1220",
    "hover_text": "#F8FAFC",
    "nav_hover": "#1D2940",
    "nav_active_bg": "#13333A",
    "nav_active_text": "#FFFFFF",
    "disclaimer_bg": "#3B2A12",
    "disclaimer_border": "#F59E0B",
    "disclaimer_text": "#FDE68A",
    "shadow": "0 1px 4px rgba(0, 0, 0, 0.35)",
    "logo_body": "#2DD4BF",
    "logo_tab": "#38BDF8",
    "logo_hole": "#111A2C",
    "logo_word": "#F1F5F9",
    "logo_sub": "#CBD5E1",
    "mcb": "#60A5FA",
    "mccb": "#2DD4BF",
    "approved": "#4ADE80",
    "rejected": "#F87171",
    "heatmap_low": "#1D2940",
    "heatmap_mid": "#0D9488",
    "heatmap_high": "#5EEAD4",
}


def get_theme_name() -> str:
    """Return active theme name ('Light' or 'Dark')."""
    val = st.session_state.get(THEME_STATE_KEY, "Light")
    return "Dark" if val == "Dark" else "Light"


def get_tokens(theme_name: str | None = None) -> dict[str, str]:
    """Return design token dictionary for the active or requested theme."""
    name = theme_name or get_theme_name()
    return DARK_TOKENS if name == "Dark" else LIGHT_TOKENS


def get_family_colors(theme_name: str | None = None) -> dict[str, str]:
    t = get_tokens(theme_name)
    return {"MCB": t["mcb"], "MCCB": t["mccb"]}


def get_status_colors(theme_name: str | None = None) -> dict[str, str]:
    t = get_tokens(theme_name)
    return {"Approved": t["approved"], "Rejected": t["rejected"]}


def render_logo_svg(theme_name: str | None = None) -> str:
    """Return theme-aware inline SVG logo for VoltEdge."""
    t = get_tokens(theme_name)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 62" width="100%" '
        'style="max-width:236px;height:auto;display:block;" role="img" aria-label="VoltEdge Reliability Intelligence">'
        '<g transform="translate(4,5)">'
        f'<rect x="10" y="2" width="32" height="48" rx="4" fill="{t["logo_body"]}"/>'
        f'<path d="M42 18 L49 21 L49 31 L42 34 Z" fill="{t["logo_tab"]}"/>'
        f'<circle cx="26" cy="9" r="3" fill="{t["logo_hole"]}"/>'
        f'<circle cx="26" cy="43" r="3" fill="{t["logo_hole"]}"/>'
        f'<path d="M18 29 L27 14 L25 25 L35 23 L22 40 L25 29 Z" fill="{t["teal_bright"] if t["name"] == "Light" else "#0B1220"}"/>'
        "</g>"
        f'<text x="64" y="33" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="27" font-weight="700" letter-spacing="-0.4" fill="{t["logo_word"]}">'
        f'Volt<tspan fill="{t["teal_bright"]}">Edge</tspan></text>'
        f'<text x="65" y="48" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="9" font-weight="700" letter-spacing="1.6" fill="{t["logo_sub"]}">'
        "RELIABILITY INTELLIGENCE</text></svg>"
    )


def build_theme_css(t: dict[str, str]) -> str:
    """Build minimal, cohesive, high-contrast CSS for both Light and Dark themes."""
    return f"""
    <style>
    :root {{
      --ve-bg: {t["bg"]};
      --ve-sidebar: {t["sidebar_bg"]};
      --ve-card: {t["card"]};
      --ve-surface-alt: {t["surface_alt"]};
      --ve-border: {t["border"]};
      --ve-border-subtle: {t["border_subtle"]};
      --ve-text: {t["text"]};
      --ve-text-body: {t["text_body"]};
      --ve-muted: {t["muted"]};
      --ve-accent: {t["teal_bright"]};
      --ve-accent-strong: {t["navy_2"]};
      --ve-positive: {t["positive"]};
      --ve-warning: {t["warning_bar"]};
      --ve-critical: {t["critical_bar"]};
      --ve-shadow: {t["shadow"]};
    }}

    /* App canvas & typography */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
      background-color: var(--ve-bg);
      color: var(--ve-text);
      font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
    }}
    .block-container {{
      padding-top: 1.25rem;
      padding-bottom: 2.2rem;
      max-width: 1380px;
    }}
    p, li, label, span, [data-testid="stMarkdownContainer"] {{
      color: var(--ve-text-body);
    }}
    [data-testid="stCaptionContainer"], .stCaption {{
      color: var(--ve-muted);
    }}

    /* Sidebar surfaces, contrast, and nav highlights */
    [data-testid="stSidebar"] {{
      background-color: var(--ve-sidebar);
      border-right: 1px solid var(--ve-border);
    }}
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div {{
      color: var(--ve-text-body);
    }}
    [data-testid="stSidebarNav"] a {{
      border-radius: 7px;
      margin: 2px 8px;
      padding: 0.42rem 0.65rem;
    }}
    [data-testid="stSidebarNav"] a span {{
      color: var(--ve-text);
      font-weight: 500;
    }}
    [data-testid="stSidebarNav"] a:hover {{
      background-color: {t["nav_hover"]};
    }}
    [data-testid="stSidebarNav"] a[aria-current="page"] {{
      background-color: {t["nav_active_bg"]};
      border-left: 3px solid var(--ve-accent);
    }}
    [data-testid="stSidebarNav"] a[aria-current="page"] span {{
      color: {t["nav_active_text"]};
      font-weight: 700;
    }}

    /* Expanders & form surfaces in both modes */
    [data-testid="stExpander"] {{
      background-color: var(--ve-card);
      border: 1px solid var(--ve-border);
      border-radius: 10px;
    }}
    [data-testid="stExpander"] summary span,
    [data-testid="stExpander"] summary p {{
      color: var(--ve-text);
      font-weight: 600;
    }}
    [data-testid="stMetricValue"] {{
      color: var(--ve-text);
    }}
    [data-testid="stMetricLabel"] p {{
      color: var(--ve-muted);
    }}

    /* Page header */
    .ve-header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 1rem;
      padding: 0.25rem 0 0.9rem 0;
      border-bottom: 1px solid var(--ve-border);
      margin-bottom: 1.15rem;
    }}
    .ve-title {{
      font-size: 1.65rem;
      font-weight: 700;
      color: var(--ve-text);
      margin: 0;
      line-height: 1.22;
      letter-spacing: -0.015em;
    }}
    .ve-subtitle {{
      font-size: 0.92rem;
      color: var(--ve-muted);
      margin: 0.3rem 0 0 0;
      line-height: 1.4;
    }}
    .ve-badge {{
      display: inline-block;
      font-size: 0.72rem;
      font-weight: 700;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: {t["badge_text"]};
      background-color: {t["badge_bg"]};
      border: 1px solid {t["badge_border"]};
      border-radius: 999px;
      padding: 0.3rem 0.75rem;
      white-space: nowrap;
    }}

    /* Disclaimer box in sidebar */
    .ve-disclaimer {{
      background-color: {t["disclaimer_bg"]};
      border: 1px solid {t["disclaimer_border"]};
      border-left: 4px solid {t["disclaimer_border"]};
      border-radius: 7px;
      padding: 0.55rem 0.7rem;
      font-size: 0.79rem;
      line-height: 1.38;
      color: {t["disclaimer_text"]};
      margin: 0.45rem 0 0.65rem 0;
    }}

    /* Responsive equal-height KPI grid */
    .ve-kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
      gap: 0.8rem;
      margin: 0.25rem 0 0.95rem 0;
      align-items: stretch;
    }}
    .ve-kpi {{
      background: var(--ve-card);
      border: 1px solid var(--ve-border);
      border-top: 3px solid var(--ve-accent-strong);
      border-radius: 10px;
      padding: 0.9rem 1rem;
      box-shadow: var(--ve-shadow);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      min-height: 112px;
      box-sizing: border-box;
    }}
    .ve-kpi.accent {{ border-top-color: var(--ve-accent); }}
    .ve-kpi.positive {{ border-top-color: var(--ve-positive); }}
    .ve-kpi.warning {{ border-top-color: var(--ve-warning); }}
    .ve-kpi.critical {{ border-top-color: var(--ve-critical); }}
    .ve-kpi-label {{
      font-size: 0.73rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.045em;
      color: var(--ve-muted);
      line-height: 1.3;
      margin-bottom: 0.35rem;
    }}
    .ve-kpi-value {{
      font-size: clamp(1.06rem, 1.32vw, 1.42rem);
      font-weight: 700;
      color: var(--ve-text);
      line-height: 1.2;
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      margin-bottom: 0.3rem;
    }}
    .ve-kpi-value.wrap-ok {{
      white-space: normal;
      font-size: clamp(0.98rem, 1.15vw, 1.2rem);
    }}
    .ve-kpi-sub {{
      font-size: 0.76rem;
      color: var(--ve-muted);
      line-height: 1.35;
    }}

    /* Section headings */
    .ve-section {{
      font-size: 1.08rem;
      font-weight: 700;
      color: var(--ve-text);
      margin: 1.35rem 0 0.6rem 0;
      padding-bottom: 0.3rem;
      border-bottom: 1px solid var(--ve-border-subtle);
    }}

    /* Insight box & methodology callout */
    .ve-insight-box {{
      background: var(--ve-card);
      border: 1px solid var(--ve-border);
      border-left: 4px solid var(--ve-accent);
      border-radius: 8px;
      padding: 0.9rem 1.15rem;
      box-shadow: var(--ve-shadow);
    }}
    .ve-insight-box ul {{
      margin: 0.2rem 0;
      padding-left: 1.15rem;
    }}
    .ve-insight-box li {{
      color: var(--ve-text-body);
      font-size: 0.9rem;
      margin-bottom: 0.4rem;
      line-height: 1.48;
    }}
    .ve-note {{
      background: var(--ve-surface-alt);
      border: 1px solid var(--ve-border);
      border-left: 3px solid var(--ve-accent-strong);
      border-radius: 7px;
      padding: 0.68rem 0.95rem;
      font-size: 0.85rem;
      line-height: 1.45;
      color: var(--ve-text-body);
      margin: 0.45rem 0 1rem 0;
    }}
    .ve-note code {{
      color: var(--ve-text);
      background: var(--ve-card);
      border: 1px solid var(--ve-border-subtle);
      padding: 0.05rem 0.32rem;
      border-radius: 4px;
    }}
    .ve-filter-note {{
      font-size: 0.82rem;
      color: var(--ve-muted);
      margin: 0.25rem 0 0.75rem 0;
    }}

    /* Chart card subtle frame */
    [data-testid="stPlotlyChart"] {{
      background: var(--ve-card);
      border: 1px solid var(--ve-border);
      border-radius: 10px;
      padding: 0.25rem 0.25rem 0.1rem 0.25rem;
      box-shadow: var(--ve-shadow);
      margin-bottom: 0.65rem;
    }}

    /* Footer */
    .ve-footer {{
      margin-top: 2rem;
      padding-top: 0.85rem;
      border-top: 1px solid var(--ve-border);
      font-size: 0.78rem;
      color: var(--ve-muted);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 0.5rem;
    }}

    /* Responsive adjustments */
    @media (max-width: 1100px) {{
      .ve-kpi-grid {{
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }}
    }}
    @media (max-width: 768px) {{
      .ve-header {{
        flex-direction: column;
        gap: 0.5rem;
      }}
      .ve-kpi-grid {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }}
    }}
    </style>
    """
