"""
Navbar component — horizontal top navigation bar for all dashboard pages.
"""

import streamlit as st


def render_top_navbar():
    """Render a premium top navigation bar with highlighted current page."""
    # Custom CSS for horizontal navbar look
    st.markdown("""
    <style>
        /* Navbar container */
        .nav-container {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: linear-gradient(135deg, #1A1D29 0%, #252836 100%);
            border: 1px solid rgba(108, 99, 255, 0.2);
            border-radius: 12px;
            padding: 0.5rem 1.5rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        }

        .nav-brand {
            font-size: 1.3rem;
            font-weight: 700;
            background: linear-gradient(135deg, #6C63FF 0%, #4ECDC4 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-decoration: none;
        }

        .nav-links {
            display: flex;
            gap: 1rem;
        }
    </style>
    """, unsafe_allow_html=True)

    # We use columns to render clean Streamlit buttons styled horizontally
    cols = st.columns([3, 1, 1, 1, 1, 1, 1.2])

    with cols[0]:
        st.markdown('<div style="padding-top: 6px;"><span class="nav-brand">📊 Benchmark Intelligence</span></div>', unsafe_allow_html=True)

    # Render buttons and map to st.switch_page
    with cols[1]:
        if st.button("🏠 Home", key="nav_home", use_container_width=True):
            st.switch_page("streamlit_app.py")

    with cols[2]:
        if st.button("🔍 Search", key="nav_search", use_container_width=True):
            st.switch_page("pages/1_🔍_Search.py")

    with cols[3]:
        if st.button("📊 Trends", key="nav_trends", use_container_width=True):
            st.switch_page("pages/2_📊_Trends.py")

    with cols[4]:
        if st.button("🏢 Compare", key="nav_compare", use_container_width=True):
            st.switch_page("pages/3_🏢_Compare.py")

    with cols[5]:
        if st.button("🤖 Insights", key="nav_insights", use_container_width=True):
            st.switch_page("pages/4_🤖_AI_Insights.py")

    with cols[6]:
        if st.button("⚙️ Sources", key="nav_sources", use_container_width=True):
            st.switch_page("pages/5_⚙️_Data_Sources.py")

    st.markdown('<hr style="margin-top: 0.5rem; margin-bottom: 1.5rem; border-color: rgba(255,255,255,0.05);">', unsafe_allow_html=True)
