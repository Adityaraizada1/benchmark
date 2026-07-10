"""
🏢 Compare — Side-by-side benchmark comparison with radar charts.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
from db.mongodb import get_db
from config.settings import DEPARTMENTS, INDUSTRIES, COMPANY_SIZES, PILLARS
from dashboard.components.pillar_radar import render_radar_chart, render_pillar_bars
from dashboard.components.navbar import render_top_navbar

st.set_page_config(page_title="Compare", page_icon="🏢", layout="wide", initial_sidebar_state="collapsed")

# ── Render top navbar ──
render_top_navbar()

st.markdown("# 🏢 Benchmark Comparison")
st.markdown("Compare pillar performance across departments, industries, or company sizes.")
st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

# ── Comparison Mode ──
compare_by = st.radio(
    "Compare by",
    ["Department", "Industry", "Company Size"],
    horizontal=True,
)


@st.cache_data(ttl=300)
def get_pillar_scores(filter_col, filter_val, year=None):
    """Get average pillar scores for a given filter."""
    db = get_db()
    match_stage = {
        filter_col: filter_val,
        "scores.pillar": {"$exists": True},
        "scores.normalized_score": {"$exists": True}
    }
    if year:
        try:
            match_stage["year"] = int(year)
        except (ValueError, TypeError):
            pass

    pipeline = [
        {"$match": match_stage},
        {
            "$group": {
                "_id": "$scores.pillar",
                "avg_score": {"$avg": "$scores.normalized_score"}
            }
        }
    ]

    results = list(db.benchmarks.aggregate(pipeline))
    return {r["_id"]: round(r["avg_score"], 1) for r in results}



# ── Selection ──
if compare_by == "Department":
    options = DEPARTMENTS
    filter_col = "department"
elif compare_by == "Industry":
    options = INDUSTRIES
    filter_col = "industry"
else:
    options = COMPANY_SIZES
    filter_col = "company_size"

col1, col2 = st.columns(2)
with col1:
    selection_a = st.selectbox(f"{compare_by} A", options, index=0)
with col2:
    selection_b = st.selectbox(f"{compare_by} B", options, index=min(1, len(options) - 1))

year_filter = st.selectbox("Year", [None, 2024, 2023, 2022, 2021, 2020], index=0,
                            format_func=lambda x: "All Years" if x is None else str(x))

# ── Comparison Charts ──
scores_a = get_pillar_scores(filter_col, selection_a, year_filter)
scores_b = get_pillar_scores(filter_col, selection_b, year_filter)

if not scores_a and not scores_b:
    st.info("No comparison data available. Run the pipeline first.")
    st.stop()

st.markdown("---")

col_radar, col_bars = st.columns([3, 2])

with col_radar:
    st.markdown(f"### 🎯 Radar Comparison")
    render_radar_chart(
        pillar_scores=scores_a,
        title=selection_a,
        comparison=scores_b,
        comparison_label=selection_b,
    )

with col_bars:
    st.markdown(f"### 📊 {selection_a}")
    render_pillar_bars(scores_a, selection_a)
    st.markdown(f"### 📊 {selection_b}")
    render_pillar_bars(scores_b, selection_b)

# ── Detailed Comparison Table ──
st.markdown("---")
st.markdown("### 📋 Detailed Comparison")

import pandas as pd

comparison_data = []
for pillar in PILLARS:
    score_a = scores_a.get(pillar, 0)
    score_b = scores_b.get(pillar, 0)
    diff = score_a - score_b
    winner = selection_a if diff > 0 else selection_b if diff < 0 else "Tie"

    comparison_data.append({
        "Pillar": pillar,
        f"{selection_a} Score": score_a,
        f"{selection_b} Score": score_b,
        "Difference": f"{diff:+.1f}",
        "Leader": winner,
    })

st.dataframe(pd.DataFrame(comparison_data), use_container_width=True, hide_index=True)
