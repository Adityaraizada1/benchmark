"""
Benchmark Intelligence Dashboard — Main Entry Point.

A premium, dark-themed Streamlit dashboard for exploring, comparing,
and analyzing benchmarks across departments and industries.
"""

import sys
import os
import streamlit as st

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ──────────────────────────────────────────────
# Page Configuration
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Benchmark Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ──────────────────────────────────────────────
# Custom CSS — Premium Dark Theme
# ──────────────────────────────────────────────
st.markdown("""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global font */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Main header styling */
    .main-header {
        background: linear-gradient(135deg, #6C63FF 0%, #4ECDC4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0;
        letter-spacing: -0.5px;
    }

    .sub-header {
        color: #8B8D97;
        font-size: 1.1rem;
        font-weight: 300;
        margin-top: -10px;
        margin-bottom: 2rem;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(145deg, #1A1D29 0%, #252836 100%);
        border: 1px solid rgba(108, 99, 255, 0.2);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }

    .metric-card:hover {
        border-color: rgba(108, 99, 255, 0.5);
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(108, 99, 255, 0.15);
    }

    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #6C63FF, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .metric-label {
        color: #8B8D97;
        font-size: 0.85rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 0.5rem;
    }

    /* Score badge */
    .score-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
    }

    .score-high { background: rgba(78, 205, 196, 0.2); color: #4ECDC4; }
    .score-mid { background: rgba(255, 193, 7, 0.2); color: #FFC107; }
    .score-low { background: rgba(255, 107, 107, 0.2); color: #FF6B6B; }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0E1117 0%, #1A1D29 100%);
    }

    section[data-testid="stSidebar"] .stMarkdown h1 {
        font-size: 1.3rem;
        font-weight: 600;
    }

    /* Remove Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Table styling */
    .dataframe {
        border: none !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
    }

    /* Glass effect containers */
    .glass-container {
        background: rgba(26, 29, 41, 0.7);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(108, 99, 255, 0.15);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }

    /* Divider */
    .gradient-divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, #6C63FF, #4ECDC4, transparent);
        margin: 1.5rem 0;
        border: none;
    }

    /* Pulse animation for live indicators */
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }

    .live-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #4ECDC4;
        display: inline-block;
        animation: pulse 2s infinite;
        margin-right: 6px;
    }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Initialize Database (ensure collections & indexes exist)
# ──────────────────────────────────────────────
@st.cache_resource
def init_db():
    """Initialize database on first load."""
    from db.mongodb import init_mongodb
    init_mongodb()
    return True

init_db()


# ──────────────────────────────────────────────
# Home Page Content
# ──────────────────────────────────────────────
# ── Render top navbar ──
from dashboard.components.navbar import render_top_navbar
render_top_navbar()

st.markdown('<p class="main-header">📊 Benchmark Intelligence</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Research · Compare · Optimize — Powered by AI</p>', unsafe_allow_html=True)
st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)


# Quick Stats
@st.cache_data(ttl=300)
def get_overview_stats():
    from db.mongodb import get_db
    db = get_db()
    total_benchmarks = db.benchmarks.count_documents({})
    total_kpis = len(db.benchmarks.distinct("kpi_name"))
    total_sources = db.data_sources.count_documents({})

    avg_score_cursor = db.benchmarks.aggregate([
        {"$match": {"scores.normalized_score": {"$exists": True}}},
        {"$group": {"_id": None, "avg_score": {"$avg": "$scores.normalized_score"}}}
    ])
    avg_score_list = list(avg_score_cursor)
    avg_score = avg_score_list[0]["avg_score"] if avg_score_list else 0.0

    departments = len(db.benchmarks.distinct("department"))
    industries = len(db.benchmarks.distinct("industry"))
    return {
        "benchmarks": total_benchmarks,
        "kpis": total_kpis,
        "sources": total_sources,
        "avg_score": round(avg_score, 1),
        "departments": departments,
        "industries": industries,
    }


stats = get_overview_stats()

# Metric Cards
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{stats['benchmarks']:,}</div>
        <div class="metric-label">Total Benchmarks</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{stats['kpis']}</div>
        <div class="metric-label">Unique KPIs</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{stats['sources']}</div>
        <div class="metric-label">Data Sources</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{stats['avg_score']}</div>
        <div class="metric-label">Avg Score (0-100)</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("")

# Department Overview
col_left, col_right = st.columns([3, 2])

with col_left:
    st.markdown("### 🏢 Department Coverage")

    if stats["benchmarks"] > 0:
        from db.mongodb import get_db
        import pandas as pd

        @st.cache_data(ttl=300)
        def get_dept_overview():
            db = get_db()
            pipeline = [
                {
                    "$group": {
                        "_id": "$department",
                        "count": {"$sum": 1},
                        "kpis": {"$addToSet": "$kpi_name"},
                        "avg_score": {"$avg": "$scores.normalized_score"}
                    }
                },
                {"$sort": {"count": -1}}
            ]
            results = list(db.benchmarks.aggregate(pipeline))
            return [
                {
                    "Department": r["_id"],
                    "Benchmarks": r["count"],
                    "KPIs": len(r["kpis"]),
                    "Avg Score": round(r["avg_score"], 1) if r["avg_score"] is not None else "–",
                }
                for r in results
            ]

        dept_data = get_dept_overview()
        if dept_data:
            st.dataframe(
                pd.DataFrame(dept_data),
                use_container_width=True,
                hide_index=True,
            )

        st.markdown("---")
        st.markdown("### 🎯 System Performance Highlights")

        @st.cache_data(ttl=300)
        def get_kpi_highlights():
            db = get_db()
            # Top 5 performing KPIs
            top_cursor = db.benchmarks.find({"scores.normalized_score": {"$exists": True}}).sort("scores.normalized_score", -1).limit(5)
            # Bottom 5 performing KPIs
            bottom_cursor = db.benchmarks.find({"scores.normalized_score": {"$exists": True}}).sort("scores.normalized_score", 1).limit(5)

            top_list = [
                {
                    "KPI": doc.get("kpi_name"),
                    "Department": doc.get("department"),
                    "Value": f"{doc.get('kpi_value')} {doc.get('unit', '')}",
                    "Score": doc["scores"].get("normalized_score")
                } for doc in top_cursor
            ]
            bottom_list = [
                {
                    "KPI": doc.get("kpi_name"),
                    "Department": doc.get("department"),
                    "Value": f"{doc.get('kpi_value')} {doc.get('unit', '')}",
                    "Score": doc["scores"].get("normalized_score")
                } for doc in bottom_cursor
            ]
            return top_list, bottom_list

        top_list, bottom_list = get_kpi_highlights()

        col_top, col_bottom = st.columns(2)
        with col_top:
            st.markdown("#### 🌟 Top Performing Metrics")
            if top_list:
                st.dataframe(pd.DataFrame(top_list), use_container_width=True, hide_index=True)
            else:
                st.info("No highlight data.")

        with col_bottom:
            st.markdown("#### ⚠️ Metrics Requiring Attention")
            if bottom_list:
                st.dataframe(pd.DataFrame(bottom_list), use_container_width=True, hide_index=True)
            else:
                st.info("No alert data.")
    else:
        st.info(
            "No benchmark data yet. Run the pipeline to get started:\n\n"
            "```bash\npython scripts/run_pipeline.py\n```"
        )


with col_right:
    st.markdown("### 🚀 Quick Actions")
    st.markdown("""
    Navigate using the sidebar pages:

    - **🔍 Search** — Find and filter benchmarks
    - **📊 Trends** — View historical performance
    - **🏢 Compare** — Side-by-side analysis
    - **🤖 AI Insights** — AI-powered summaries
    - **⚙️ Data Sources** — Monitor collection health
    """)

    st.markdown("---")
    st.markdown("### 📋 System Status")
    st.markdown(f"""
    <div style="font-size: 0.9rem; color: #8B8D97;">
        <span class="live-dot"></span> System Active<br>
        📦 {stats['departments']} departments tracked<br>
        🏭 {stats['industries']} industries covered<br>
        📊 {stats['kpis']} unique KPIs monitored
    </div>
    """, unsafe_allow_html=True)
