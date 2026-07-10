"""
🔍 Search — Find and filter benchmarks across all departments.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import pandas as pd
from db.mongodb import get_db
from dashboard.components.sidebar import render_top_filters
from dashboard.components.benchmark_card import render_benchmark_table
from dashboard.components.navbar import render_top_navbar

st.set_page_config(page_title="Search Benchmarks", page_icon="🔍", layout="wide", initial_sidebar_state="collapsed")

# ── Render top navbar ──
render_top_navbar()

st.markdown("# 🔍 Search Benchmarks")
st.markdown("Find and filter benchmarks across departments, industries, and regions.")
st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

# ── Top Filters (collapsible inline) ──
filters = render_top_filters()

# ── Search Bar ──
search_query = st.text_input(
    "🔎 Search KPIs",
    placeholder="e.g., deployment frequency, NPS, revenue...",
    help="Search by KPI name — partial matches supported",
)


@st.cache_data(ttl=300)
def search_benchmarks(query, department, industry, company_size, region, year_range, pillar):
    """Query benchmarks with filters in MongoDB."""
    db = get_db()
    find_filter = {}

    if query:
        find_filter["kpi_name"] = {"$regex": query, "$options": "i"}
    if department:
        find_filter["department"] = department
    if industry:
        find_filter["industry"] = industry
    if company_size:
        find_filter["company_size"] = company_size
    if region:
        find_filter["region"] = region
    if year_range:
        find_filter["year"] = {"$gte": year_range[0], "$lte": year_range[1]}
    if pillar:
        find_filter["scores.pillar"] = pillar

    cursor = db.benchmarks.find(find_filter).sort([
        ("department", 1),
        ("kpi_name", 1),
        ("year", -1)
    ]).limit(500)

    results = []
    for doc in cursor:
        results.append({
            "kpi_name": doc.get("kpi_name"),
            "kpi_value": doc.get("kpi_value"),
            "unit": doc.get("unit", ""),
            "department": doc.get("department"),
            "industry": doc.get("industry", "All"),
            "company_size": doc.get("company_size", "All"),
            "region": doc.get("region", "Global"),
            "year": doc.get("year"),
            "score": round(doc["scores"].get("normalized_score", 0), 1) if "scores" in doc else 0,
            "pillar": doc["scores"].get("pillar", "–") if "scores" in doc else "–",
            "source": doc.get("source_name", "Unknown"),
            "is_higher_better": doc.get("is_higher_better", True),
        })
    return results



# ── Results ──
results = search_benchmarks(
    search_query,
    filters["department"],
    filters["industry"],
    filters["company_size"],
    filters["region"],
    filters["year_range"],
    filters["pillar"],
)

# Summary stats
col1, col2, col3, col4 = st.columns(4)
col1.metric("Results", len(results))
if results:
    scores = [r["score"] for r in results if r["score"]]
    col2.metric("Avg Score", f"{sum(scores)/len(scores):.1f}" if scores else "–")
    depts = set(r["department"] for r in results)
    col3.metric("Departments", len(depts))
    kpis = set(r["kpi_name"] for r in results)
    col4.metric("Unique KPIs", len(kpis))

st.markdown("---")

# View toggle
view_mode = st.radio("View", ["📋 Table", "🃏 Cards"], horizontal=True, label_visibility="collapsed")

if view_mode == "📋 Table":
    render_benchmark_table(results)
else:
    from dashboard.components.benchmark_card import render_benchmark_card
    for i in range(0, min(len(results), 20), 2):
        cols = st.columns(2)
        with cols[0]:
            render_benchmark_card(results[i])
        if i + 1 < len(results):
            with cols[1]:
                render_benchmark_card(results[i + 1])

# Export
if results:
    df = pd.DataFrame(results)
    csv = df.to_csv(index=False)
    st.download_button(
        "📥 Export CSV",
        csv,
        file_name="benchmark_export.csv",
        mime="text/csv",
    )
