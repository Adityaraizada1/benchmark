"""
Pillar radar chart component — visualizes 5-pillar benchmark profiles.
"""

import plotly.graph_objects as go
import streamlit as st

PILLAR_COLORS = {
    "Speed": "#FF6B6B",
    "Quality": "#4ECDC4",
    "Efficiency": "#6C63FF",
    "Business Impact": "#FFC107",
    "Collaboration": "#2ECC71",
}

PILLAR_ORDER = ["Speed", "Quality", "Efficiency", "Business Impact", "Collaboration"]


def render_radar_chart(
    pillar_scores: dict[str, float],
    title: str = "Pillar Profile",
    comparison: dict[str, float] = None,
    comparison_label: str = "Comparison",
):
    """
    Render a radar chart showing scores across the 5 pillars.

    Args:
        pillar_scores: Dict of pillar → score (0-100)
        title: Chart title
        comparison: Optional second profile for overlay
        comparison_label: Label for the comparison profile
    """
    categories = PILLAR_ORDER
    values = [pillar_scores.get(p, 0) for p in categories]
    values.append(values[0])  # Close the polygon
    categories_closed = categories + [categories[0]]

    fig = go.Figure()

    # Primary profile
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories_closed,
        fill="toself",
        fillcolor="rgba(108, 99, 255, 0.15)",
        line=dict(color="#6C63FF", width=2),
        marker=dict(size=8, color="#6C63FF"),
        name=title,
    ))

    # Comparison overlay
    if comparison:
        comp_values = [comparison.get(p, 0) for p in categories]
        comp_values.append(comp_values[0])
        fig.add_trace(go.Scatterpolar(
            r=comp_values,
            theta=categories_closed,
            fill="toself",
            fillcolor="rgba(78, 205, 196, 0.1)",
            line=dict(color="#4ECDC4", width=2, dash="dash"),
            marker=dict(size=6, color="#4ECDC4"),
            name=comparison_label,
        ))

    fig.update_layout(
        polar=dict(
            bgcolor="rgba(26, 29, 41, 0.5)",
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                gridcolor="rgba(255, 255, 255, 0.1)",
                tickfont=dict(color="#8B8D97", size=10),
            ),
            angularaxis=dict(
                gridcolor="rgba(255, 255, 255, 0.1)",
                tickfont=dict(color="#E0E0E0", size=12, family="Inter"),
            ),
        ),
        showlegend=True if comparison else False,
        paper_bgcolor="#1A1D29",
        font=dict(color="#E0E0E0", family="Inter"),
        margin=dict(l=80, r=80, t=40, b=40),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8B8D97"),
        ),
    )

    st.plotly_chart(fig, use_container_width=True)


def render_pillar_bars(pillar_scores: dict[str, float], title: str = "Pillar Scores"):
    """Render horizontal bar chart of pillar scores."""
    pillars = PILLAR_ORDER
    scores = [pillar_scores.get(p, 0) for p in pillars]
    colors = [PILLAR_COLORS[p] for p in pillars]

    fig = go.Figure(go.Bar(
        x=scores,
        y=pillars,
        orientation="h",
        marker=dict(
            color=colors,
            line=dict(width=0),
        ),
        text=[f"{s:.1f}" for s in scores],
        textposition="auto",
        textfont=dict(color="white", size=12),
    ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#E0E0E0", family="Inter")),
        paper_bgcolor="#1A1D29",
        plot_bgcolor="#1A1D29",
        font=dict(color="#8B8D97", family="Inter"),
        margin=dict(l=120, r=20, t=50, b=20),
        xaxis=dict(
            range=[0, 100],
            gridcolor="rgba(255,255,255,0.05)",
            title="Score",
        ),
        yaxis=dict(autorange="reversed"),
        height=300,
    )

    st.plotly_chart(fig, use_container_width=True)
