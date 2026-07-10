"""
AI Insights display component.
"""

import streamlit as st


def render_ai_summary(summary: str, title: str = "AI Analysis"):
    """Render an AI-generated summary in a styled container."""
    st.markdown(f"""
    <div class="glass-container">
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 12px;">
            <span style="font-size: 1.3rem;">🤖</span>
            <span style="font-size: 1.1rem; font-weight: 600; color: #E0E0E0;">{title}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(summary)


def render_gap_card(gap: dict):
    """Render a single gap analysis card."""
    status = gap.get("status", "below")
    color = "#4ECDC4" if status == "above" else "#FF6B6B"
    icon = "✅" if status == "above" else "⚠️"
    gap_pct = gap.get("gap_pct", 0)

    st.markdown(f"""
    <div style="
        background: linear-gradient(145deg, #1A1D29, #252836);
        border-left: 4px solid {color};
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
    ">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <span style="font-size: 1rem; font-weight: 600; color: #E0E0E0;">
                    {icon} {gap.get('kpi_name', 'N/A')}
                </span>
                <span style="font-size: 0.8rem; color: #8B8D97; margin-left: 8px;">
                    [{gap.get('pillar', '')}]
                </span>
            </div>
            <div style="
                font-size: 1rem; font-weight: 700;
                color: {color};
            ">
                {gap_pct:+.1f} pts
            </div>
        </div>
        <div style="margin-top: 8px; font-size: 0.85rem; color: #8B8D97;">
            Your: <strong style="color: #E0E0E0;">{gap.get('user_value', 'N/A')} {gap.get('unit', '')}</strong>
            (Score: {gap.get('user_score', 0):.0f})
            &nbsp;→&nbsp;
            Benchmark: <strong style="color: #E0E0E0;">{gap.get('benchmark_median', 'N/A')} {gap.get('unit', '')}</strong>
            (Score: {gap.get('benchmark_score', 0):.0f})
        </div>
        <div style="margin-top: 6px; font-size: 0.8rem; color: #6C63FF; font-style: italic;">
            💡 {gap.get('recommendation', '')}
        </div>
    </div>
    """, unsafe_allow_html=True)
