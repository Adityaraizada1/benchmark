"""
🤖 AI Insights — AI-powered benchmark summaries and gap analysis.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
from db.mongodb import get_db
from config.settings import DEPARTMENTS, INDUSTRIES, OLLAMA_HOST, OLLAMA_MODEL
from dashboard.components.ai_insights import render_ai_summary, render_gap_card
from ai.summarizer import summarize_benchmarks
from ai.gap_analyzer import analyze_gaps, get_gap_summary
from ai.local_llm import is_ollama_available
from dashboard.components.navbar import render_top_navbar

st.set_page_config(page_title="AI Insights", page_icon="🤖", layout="wide", initial_sidebar_state="collapsed")

# ── Render top navbar ──
render_top_navbar()

st.markdown("# 🤖 AI-Powered Insights")
st.markdown("Get intelligent summaries and performance gap analysis.")
st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

# Check Ollama connection
ollama_active = is_ollama_available()
if ollama_active:
    st.success(f"🟢 Connected to local offline Ollama server ({OLLAMA_MODEL} at {OLLAMA_HOST}). Insights will be LLM-enriched.")
else:
    st.info("💡 Local Ollama server is offline. Standard deterministic rule-based analysis is fully active.")

tab1, tab2 = st.tabs(["📝 Benchmark Summary", "📊 Gap Analysis"])

# ── Tab 1: AI Summary ──
with tab1:
    col1, col2 = st.columns(2)
    with col1:
        dept = st.selectbox("Department", ["All"] + DEPARTMENTS, key="summary_dept")
    with col2:
        industry = st.selectbox("Industry", ["All"] + INDUSTRIES, key="summary_industry")

    if st.button("🚀 Generate Summary", type="primary", use_container_width=True):
        with st.spinner("Analyzing benchmarks..."):
            db = get_db()
            find_filter = {}
            if dept != "All":
                find_filter["department"] = dept
            if industry != "All":
                find_filter["industry"] = industry

            cursor = db.benchmarks.find(find_filter).sort([("year", -1)]).limit(50)
            benchmark_data = []
            for doc in cursor:
                benchmark_data.append({
                    "kpi_name": doc.get("kpi_name"),
                    "kpi_value": doc.get("kpi_value"),
                    "unit": doc.get("unit", ""),
                    "department": doc.get("department"),
                    "year": doc.get("year"),
                    "score": round(doc["scores"].get("normalized_score", 50), 1) if "scores" in doc else 50,
                    "pillar": doc["scores"].get("pillar", "–") if "scores" in doc else "–",
                })

            if benchmark_data:
                summary = summarize_benchmarks(
                    benchmark_data,
                    department=dept,
                    industry=industry,
                )
                render_ai_summary(summary, f"Benchmark Intelligence — {dept} ({industry})")
            else:
                st.warning("No benchmarks found for the selected filters.")

# ── Tab 2: Gap Analysis ──
with tab2:
    st.markdown("### 📊 Compare Your KPIs Against Benchmarks")
    st.markdown("Enter your values below and see where you stand.")

    col1, col2 = st.columns(2)
    with col1:
        gap_dept = st.selectbox("Department", DEPARTMENTS, key="gap_dept")
    with col2:
        gap_industry = st.selectbox("Industry", ["All Industries"] + INDUSTRIES, key="gap_industry")

    # Get available KPIs for the selected department using PyMongo
    @st.cache_data(ttl=300)
    def get_dept_kpis(department):
        db = get_db()
        pipeline = [
            {"$match": {"department": department}},
            {"$group": {"_id": "$kpi_name", "unit": {"$first": "$unit"}}}
        ]
        results = list(db.benchmarks.aggregate(pipeline))
        return [(r["_id"], r["unit"] or "") for r in results]


    available_kpis = get_dept_kpis(gap_dept)

    if not available_kpis:
        st.info(f"No benchmarks available for {gap_dept}. Run the pipeline first.")
    else:
        st.markdown(f"**Enter your values for {gap_dept} KPIs:**")

        user_values = {}
        cols = st.columns(2)
        for i, (kpi_name, unit) in enumerate(available_kpis[:10]):
            with cols[i % 2]:
                val = st.number_input(
                    f"{kpi_name} ({unit})" if unit else kpi_name,
                    min_value=0.0,
                    value=0.0,
                    step=0.1,
                    key=f"gap_{kpi_name}",
                )
                if val > 0:
                    user_values[kpi_name] = val

        if st.button("🎯 Analyze Gaps", type="primary", use_container_width=True):
            if not user_values:
                st.warning("Enter at least one KPI value to analyze.")
            else:
                with st.spinner("Analyzing performance gaps..."):
                    gaps = analyze_gaps(
                        user_values=user_values,
                        department=gap_dept,
                        industry=gap_industry,
                    )

                    if gaps:
                        # Summary
                        summary = get_gap_summary(gaps)
                        st.markdown(summary)

                        # Individual gap cards
                        st.markdown("### 📋 Detailed Gap Breakdown")
                        for gap in gaps:
                            render_gap_card(gap)
                    else:
                        st.info("Could not find matching benchmarks for comparison.")
