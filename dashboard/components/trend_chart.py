"""
Trend chart component — Plotly time-series visualizations.
"""

import plotly.graph_objects as go
import plotly.express as px
import streamlit as st


# ──────────────────────────────────────────────
# Color palette
# ──────────────────────────────────────────────
COLORS = {
    "primary": "#6C63FF",
    "secondary": "#4ECDC4",
    "accent": "#FF6B6B",
    "warning": "#FFC107",
    "success": "#2ECC71",
    "bg": "#0E1117",
    "card_bg": "#1A1D29",
    "text": "#E0E0E0",
    "text_dim": "#8B8D97",
}

PILLAR_COLORS = {
    "Speed": "#FF6B6B",
    "Quality": "#4ECDC4",
    "Efficiency": "#6C63FF",
    "Business Impact": "#FFC107",
    "Collaboration": "#2ECC71",
}


def _base_layout(title: str = "") -> dict:
    """Standard dark-theme layout for all charts."""
    return dict(
        title=dict(text=title, font=dict(size=16, color=COLORS["text"], family="Inter")),
        paper_bgcolor=COLORS["card_bg"],
        plot_bgcolor=COLORS["card_bg"],
        font=dict(color=COLORS["text_dim"], family="Inter"),
        margin=dict(l=40, r=20, t=50, b=40),
        xaxis=dict(
            gridcolor="rgba(255,255,255,0.05)",
            zerolinecolor="rgba(255,255,255,0.1)",
        ),
        yaxis=dict(
            gridcolor="rgba(255,255,255,0.05)",
            zerolinecolor="rgba(255,255,255,0.1)",
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=COLORS["text_dim"]),
        ),
    )


def render_trend_line(
    years: list[int],
    values: list[float],
    kpi_name: str,
    unit: str = "",
    scores: list[float] = None,
):
    """Render a time-series line chart with optional score overlay."""
    fig = go.Figure()

    # Value line
    fig.add_trace(go.Scatter(
        x=years,
        y=values,
        mode="lines+markers",
        name=f"{kpi_name} ({unit})",
        line=dict(color=COLORS["primary"], width=3),
        marker=dict(size=8, color=COLORS["primary"], line=dict(width=2, color=COLORS["bg"])),
        fill="tozeroy",
        fillcolor="rgba(108, 99, 255, 0.1)",
    ))

    # Score overlay (secondary y-axis)
    if scores:
        fig.add_trace(go.Scatter(
            x=years,
            y=scores,
            mode="lines+markers",
            name="Normalized Score",
            line=dict(color=COLORS["secondary"], width=2, dash="dot"),
            marker=dict(size=6, color=COLORS["secondary"]),
            yaxis="y2",
        ))
        fig.update_layout(
            yaxis2=dict(
                title="Score (0-100)",
                overlaying="y",
                side="right",
                gridcolor="rgba(255,255,255,0.03)",
                range=[0, 100],
            ),
        )

    fig.update_layout(**_base_layout(f"📈 {kpi_name} — Trend Over Time"))
    fig.update_layout(
        yaxis_title=f"Value ({unit})" if unit else "Value",
        hovermode="x unified",
    )

    st.plotly_chart(fig, use_container_width=True)


def render_multi_trend(trend_data: dict[str, list[dict]], title: str = "Trends"):
    """
    Render multiple KPIs on one chart.
    trend_data: {kpi_name: [{year, avg_value, avg_score}, ...]}
    """
    fig = go.Figure()
    colors = list(PILLAR_COLORS.values())

    for i, (kpi_name, data) in enumerate(trend_data.items()):
        years = [d["year"] for d in data]
        values = [d["avg_score"] for d in data]
        color = colors[i % len(colors)]

        fig.add_trace(go.Scatter(
            x=years,
            y=values,
            mode="lines+markers",
            name=kpi_name,
            line=dict(color=color, width=2),
            marker=dict(size=6, color=color),
        ))

    fig.update_layout(**_base_layout(f"📊 {title}"))
    fig.update_layout(
        yaxis_title="Normalized Score (0-100)",
        yaxis=dict(range=[0, 100], gridcolor="rgba(255,255,255,0.05)"),
        hovermode="x unified",
    )

    st.plotly_chart(fig, use_container_width=True)


def render_yoy_bar(trend_data: list[dict], kpi_name: str):
    """Render year-over-year change bar chart."""
    years = [d["year"] for d in trend_data if d.get("yoy_change_pct") is not None]
    changes = [d["yoy_change_pct"] for d in trend_data if d.get("yoy_change_pct") is not None]

    if not years:
        st.info("Insufficient data for YoY comparison.")
        return

    colors = [COLORS["success"] if c >= 0 else COLORS["accent"] for c in changes]

    fig = go.Figure(go.Bar(
        x=years,
        y=changes,
        marker_color=colors,
        text=[f"{c:+.1f}%" for c in changes],
        textposition="outside",
        textfont=dict(color=COLORS["text"]),
    ))

    fig.update_layout(**_base_layout(f"📊 {kpi_name} — Year-over-Year Change"))
    fig.update_layout(
        yaxis_title="Change (%)",
        xaxis_title="Year",
    )

    st.plotly_chart(fig, use_container_width=True)
