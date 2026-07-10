"""
⚙️ Data Sources — Monitor collection health and trigger refreshes.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st
import pandas as pd
from datetime import datetime, timezone

from db.mongodb import get_db
from dashboard.components.navbar import render_top_navbar

st.set_page_config(page_title="Data Sources", page_icon="⚙️", layout="wide", initial_sidebar_state="collapsed")

# ── Render top navbar ──
render_top_navbar()

st.markdown("# ⚙️ Data Sources")
st.markdown("Monitor collection health, view source details, and trigger manual refreshes.")
st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)


@st.cache_data(ttl=60)
def get_source_status():
    db = get_db()
    sources = list(db.data_sources.find({}).sort("name", 1))
    data = []
    for s in sources:
        # Count benchmarks from this source
        bm_count = db.benchmarks.count_documents({"source_id": s["_id"]})

        last_run = s.get("last_run_at").strftime("%Y-%m-%d %H:%M") if s.get("last_run_at") else "Never"

        data.append({
            "id": str(s["_id"]),
            "Source": s["name"],
            "Type": s["source_type"],
            "URL": s.get("url") or "–",
            "Schedule": s["refresh_schedule"],
            "Status": s.get("last_run_status") or "pending",
            "Last Run": last_run,
            "Records": bm_count,
            "Active": s.get("is_active", True),
            "Message": s.get("last_run_message") or "–",
        })
    return data



sources = get_source_status()

if not sources:
    st.info(
        "No data sources registered yet. Run the pipeline to get started:\n\n"
        "```bash\npython scripts/run_pipeline.py\n```"
    )
    st.stop()

# ── Summary Metrics ──
total = len(sources)
active = sum(1 for s in sources if s["Active"])
healthy = sum(1 for s in sources if s["Status"] == "success")
total_records = sum(s["Records"] for s in sources)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Sources", total)
col2.metric("Active", f"{active}/{total}")
col3.metric("Healthy", f"{healthy}/{total}")
col4.metric("Total Records", f"{total_records:,}")

st.markdown("---")

# ── Source Table ──
st.markdown("### 📋 Source Details")

for source in sources:
    status_emoji = {"success": "🟢", "error": "🔴", "pending": "🟡"}.get(source["Status"], "⚪")

    with st.expander(f"{status_emoji} **{source['Source']}** — {source['Records']:,} records", expanded=False):
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(f"""
            - **Type:** {source['Type']}
            - **Schedule:** {source['Schedule']}
            - **Active:** {'✅' if source['Active'] else '❌'}
            """)

        with col2:
            st.markdown(f"""
            - **Last Run:** {source['Last Run']}
            - **Status:** {source['Status']}
            - **Records:** {source['Records']:,}
            """)

        with col3:
            if source['URL'] != '–':
                st.markdown(f"- **URL:** [{source['URL'][:40]}...]({source['URL']})")
            st.markdown(f"- **Message:** {source['Message'][:100]}")

# ── Manual Refresh ──
st.markdown("---")
st.markdown("### 🔄 Manual Refresh")

col_btn1, col_btn2 = st.columns(2)

with col_btn1:
    if st.button("🚀 Run Full Pipeline", type="primary", use_container_width=True):
        with st.spinner("Running full pipeline... This may take a few minutes."):
            try:
                from scripts.run_pipeline import run_pipeline
                result = run_pipeline()
                st.success(
                    f"✅ Pipeline complete in {result['elapsed_seconds']}s! "
                    f"Cleaned {result['cleaned']} records, "
                    f"normalized {result['normalized']} scores."
                )
                st.cache_data.clear()
            except Exception as e:
                st.error(f"Pipeline error: {e}")

with col_btn2:
    if st.button("📦 Run Seed Data Only", use_container_width=True):
        with st.spinner("Loading seed data..."):
            try:
                from scripts.run_pipeline import run_pipeline
                result = run_pipeline(sources=["seed"])
                st.success(f"✅ Seed data loaded! {result['cleaned']} records processed.")
                st.cache_data.clear()
            except Exception as e:
                st.error(f"Seed data error: {e}")

# ── Database Info ──
st.markdown("---")
st.markdown("### 💾 Database Info")

from config.settings import MONGO_URI, MONGO_DB
import re

def mask_mongo_uri(uri: str) -> str:
    if not uri:
        return "Not Configured"
    match = re.match(r"(mongodb(?:\+srv)?://)([^:]+):([^@]+)@(.+)", uri)
    if match:
        scheme, user, password, rest = match.groups()
        return f"{scheme}{user}:******@{rest}"
    return uri

masked_uri = mask_mongo_uri(MONGO_URI)
db_display = f"MongoDB: {masked_uri} (Database: {MONGO_DB})"
st.code(db_display, language="text")

