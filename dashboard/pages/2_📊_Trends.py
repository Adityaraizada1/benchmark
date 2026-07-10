"""
📊 Trends — Historical trend analysis with YoY comparisons.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
from db.mongodb import get_db
from dashboard.components.sidebar import render_top_filters
from dashboard.components.trend_chart import render_trend_line, render_yoy_bar, render_multi_trend
from processing.trend_analyzer import calculate_trends, get_department_summary
from dashboard.components.navbar import render_top_navbar

st.set_page_config(page_title="Trends", page_icon="📊", layout="wide", initial_sidebar_state="collapsed")

# ── Render top navbar ──
render_top_navbar()

st.markdown("# 📊 Trend Analysis")
st.markdown("Track benchmark performance over time with year-over-year comparisons.")
st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

# ── Top Filters (collapsible inline) ──
filters = render_top_filters()


@st.cache_data(ttl=300)
def get_available_kpis(department=None):
    db = get_db()
    find_filter = {"year": {"$ne": None}}
    if department:
        find_filter["department"] = department
    return sorted(db.benchmarks.distinct("kpi_name", find_filter))



available_kpis = get_available_kpis(filters["department"])

if not available_kpis:
    st.info("No trend data available. Run the pipeline first: `python scripts/run_pipeline.py`")
    st.stop()

# ── KPI Selection ──
tab1, tab2 = st.tabs(["📈 Single KPI Trend", "📊 Multi-KPI Comparison"])

with tab1:
    selected_kpi = st.selectbox("Select KPI", available_kpis, index=0)

    if selected_kpi:
        trends = calculate_trends(selected_kpi, filters["department"])

        if trends:
            col1, col2 = st.columns(2)

            with col1:
                render_trend_line(
                    years=[t["year"] for t in trends],
                    values=[t["avg_value"] for t in trends],
                    kpi_name=selected_kpi,
                    scores=[t["avg_score"] for t in trends],
                )

            with col2:
                render_yoy_bar(trends, selected_kpi)

            # Trend stats
            st.markdown("### 📋 Trend Data")
            import pandas as pd
            trend_df = pd.DataFrame(trends)
            trend_df.columns = ["Year", "Avg Value", "Avg Score", "YoY Change (%)"]
            st.dataframe(trend_df, use_container_width=True, hide_index=True)
        else:
            st.warning(f"No trend data found for '{selected_kpi}'.")

with tab2:
    selected_kpis = st.multiselect(
        "Select KPIs to compare",
        available_kpis,
        default=available_kpis[:3] if len(available_kpis) >= 3 else available_kpis,
        max_selections=6,
    )

    if selected_kpis:
        trend_data = {}
        for kpi in selected_kpis:
            trends = calculate_trends(kpi, filters["department"])
            if trends:
                trend_data[kpi] = trends

        if trend_data:
            render_multi_trend(trend_data, "KPI Score Comparison")
        else:
            st.warning("No trend data available for selected KPIs.")

# ── Department Pillar Summary ──
st.markdown("---")
st.markdown("### 🏢 Department Pillar Summary")

dept = filters["department"] or "Engineering"
summary = get_department_summary(dept)

if summary:
    from dashboard.components.pillar_radar import render_pillar_bars
    pillar_scores = {p: s["avg_score"] for p, s in summary.items()}
    render_pillar_bars(pillar_scores, f"{dept} — Average Pillar Scores")
else:
    st.info(f"No pillar data available for {dept}.")
