"""
Benchmark card component — displays a single benchmark with score badge.
"""

import streamlit as st


def render_benchmark_card(benchmark: dict):
    """Render a styled benchmark card."""
    score = benchmark.get("score", 0)
    score_class = "score-high" if score >= 70 else "score-mid" if score >= 40 else "score-low"

    direction = "↑ Higher is better" if benchmark.get("is_higher_better", True) else "↓ Lower is better"

    st.markdown(f"""
    <div class="metric-card" style="text-align: left; margin-bottom: 1rem;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <div style="font-size: 1.1rem; font-weight: 600; color: #E0E0E0;">
                    {benchmark.get('kpi_name', 'N/A')}
                </div>
                <div style="font-size: 0.8rem; color: #8B8D97; margin-top: 4px;">
                    {benchmark.get('department', '')} · {benchmark.get('pillar', '')} · {direction}
                </div>
            </div>
            <div>
                <span class="score-badge {score_class}">{score:.0f}/100</span>
            </div>
        </div>
        <div style="margin-top: 12px; display: flex; gap: 2rem;">
            <div>
                <div style="font-size: 1.5rem; font-weight: 700; color: #E0E0E0;">
                    {benchmark.get('kpi_value', 'N/A')} <span style="font-size: 0.9rem; color: #8B8D97;">{benchmark.get('unit', '')}</span>
                </div>
            </div>
            <div style="font-size: 0.8rem; color: #8B8D97;">
                <div>🏭 {benchmark.get('industry', 'All')}</div>
                <div>📏 {benchmark.get('company_size', 'All')}</div>
                <div>🌍 {benchmark.get('region', 'Global')}</div>
                <div>📅 {benchmark.get('year', 'N/A')}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_benchmark_table(benchmarks: list[dict]):
    """Render a compact table view of benchmarks."""
    import pandas as pd

    if not benchmarks:
        st.info("No benchmarks match your filters.")
        return

    df = pd.DataFrame(benchmarks)
    display_cols = [
        col for col in ["kpi_name", "kpi_value", "unit", "score", "pillar",
                         "department", "industry", "company_size", "region", "year"]
        if col in df.columns
    ]

    # Rename for display
    col_rename = {
        "kpi_name": "KPI",
        "kpi_value": "Value",
        "unit": "Unit",
        "score": "Score",
        "pillar": "Pillar",
        "department": "Dept",
        "industry": "Industry",
        "company_size": "Size",
        "region": "Region",
        "year": "Year",
    }

    display_df = df[display_cols].rename(columns=col_rename)
    st.dataframe(display_df, use_container_width=True, hide_index=True, height=500)
