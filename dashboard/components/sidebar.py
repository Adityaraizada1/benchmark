"""
Sidebar component — shared filters for all dashboard pages.
"""

import streamlit as st
from config.settings import DEPARTMENTS, PILLARS, COMPANY_SIZES, REGIONS, INDUSTRIES


def render_sidebar_filters() -> dict:
    """
    Render the shared sidebar filter panel and return selected values,
    persisting selections in st.session_state.

    Returns:
        Dict with keys: department, industry, company_size, region, year_range, pillar
    """
    st.sidebar.markdown("## 🎯 Filters")

    # Initialize session state keys if not present
    if "filter_dept" not in st.session_state:
        st.session_state["filter_dept"] = "All"
    if "filter_industry" not in st.session_state:
        st.session_state["filter_industry"] = "All"
    if "filter_company_size" not in st.session_state:
        st.session_state["filter_company_size"] = "All"
    if "filter_region" not in st.session_state:
        st.session_state["filter_region"] = "All"
    if "filter_year_range" not in st.session_state:
        st.session_state["filter_year_range"] = (2020, 2025)
    if "filter_pillar" not in st.session_state:
        st.session_state["filter_pillar"] = "All"

    # Select box widgets bound to state values
    options_dept = ["All"] + DEPARTMENTS
    try:
        idx_dept = options_dept.index(st.session_state["filter_dept"])
    except ValueError:
        idx_dept = 0
    department = st.sidebar.selectbox(
        "Department",
        options=options_dept,
        index=idx_dept,
        key="sb_dept",
        help="Filter benchmarks by department",
    )
    st.session_state["filter_dept"] = department

    options_ind = ["All"] + INDUSTRIES
    try:
        idx_ind = options_ind.index(st.session_state["filter_industry"])
    except ValueError:
        idx_ind = 0
    industry = st.sidebar.selectbox(
        "Industry",
        options=options_ind,
        index=idx_ind,
        key="sb_ind",
        help="Filter by industry vertical",
    )
    st.session_state["filter_industry"] = industry

    options_size = ["All"] + COMPANY_SIZES
    try:
        idx_size = options_size.index(st.session_state["filter_company_size"])
    except ValueError:
        idx_size = 0
    company_size = st.sidebar.selectbox(
        "Company Size",
        options=options_size,
        index=idx_size,
        key="sb_size",
        help="Filter by company size bracket",
    )
    st.session_state["filter_company_size"] = company_size

    options_region = ["All"] + REGIONS
    try:
        idx_region = options_region.index(st.session_state["filter_region"])
    except ValueError:
        idx_region = 0
    region = st.sidebar.selectbox(
        "Region",
        options=options_region,
        index=idx_region,
        key="sb_region",
        help="Filter by geographic region",
    )
    st.session_state["filter_region"] = region

    year_range = st.sidebar.slider(
        "Year Range",
        min_value=2018,
        max_value=2026,
        value=st.session_state["filter_year_range"],
        key="sb_year_range",
        help="Filter by data year",
    )
    st.session_state["filter_year_range"] = year_range

    options_pillar = ["All"] + PILLARS
    try:
        idx_pillar = options_pillar.index(st.session_state["filter_pillar"])
    except ValueError:
        idx_pillar = 0
    pillar = st.sidebar.selectbox(
        "Pillar",
        options=options_pillar,
        index=idx_pillar,
        key="sb_pillar",
        help="Filter by benchmark pillar",
    )
    st.session_state["filter_pillar"] = pillar

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        '<p style="color: #555; font-size: 0.75rem; text-align: center;">'
        '📊 Benchmark Intelligence v1.0</p>',
        unsafe_allow_html=True,
    )

    return {
        "department": department if department != "All" else None,
        "industry": industry if industry != "All" else None,
        "company_size": company_size if company_size != "All" else None,
        "region": region if region != "All" else None,
        "year_range": year_range,
        "pillar": pillar if pillar != "All" else None,
    }


def render_top_filters() -> dict:
    """
    Render horizontal filters inside a collapsible st.expander at the top of the main area.
    """
    # Initialize session state keys if not present
    if "filter_dept" not in st.session_state:
        st.session_state["filter_dept"] = "All"
    if "filter_industry" not in st.session_state:
        st.session_state["filter_industry"] = "All"
    if "filter_company_size" not in st.session_state:
        st.session_state["filter_company_size"] = "All"
    if "filter_region" not in st.session_state:
        st.session_state["filter_region"] = "All"
    if "filter_year_range" not in st.session_state:
        st.session_state["filter_year_range"] = (2020, 2025)
    if "filter_pillar" not in st.session_state:
        st.session_state["filter_pillar"] = "All"

    with st.expander("🎯 Filter Dataset", expanded=False):
        col1, col2, col3 = st.columns(3)

        with col1:
            options_dept = ["All"] + DEPARTMENTS
            try:
                idx_dept = options_dept.index(st.session_state["filter_dept"])
            except ValueError:
                idx_dept = 0
            department = st.selectbox(
                "Department",
                options=options_dept,
                index=idx_dept,
                key="tf_dept",
                help="Filter benchmarks by department",
            )
            st.session_state["filter_dept"] = department

            options_ind = ["All"] + INDUSTRIES
            try:
                idx_ind = options_ind.index(st.session_state["filter_industry"])
            except ValueError:
                idx_ind = 0
            industry = st.selectbox(
                "Industry",
                options=options_ind,
                index=idx_ind,
                key="tf_ind",
                help="Filter by industry vertical",
            )
            st.session_state["filter_industry"] = industry

        with col2:
            options_size = ["All"] + COMPANY_SIZES
            try:
                idx_size = options_size.index(st.session_state["filter_company_size"])
            except ValueError:
                idx_size = 0
            company_size = st.selectbox(
                "Company Size",
                options=options_size,
                index=idx_size,
                key="tf_size",
                help="Filter by company size bracket",
            )
            st.session_state["filter_company_size"] = company_size

            options_region = ["All"] + REGIONS
            try:
                idx_region = options_region.index(st.session_state["filter_region"])
            except ValueError:
                idx_region = 0
            region = st.selectbox(
                "Region",
                options=options_region,
                index=idx_region,
                key="tf_region",
                help="Filter by geographic region",
            )
            st.session_state["filter_region"] = region

        with col3:
            options_pillar = ["All"] + PILLARS
            try:
                idx_pillar = options_pillar.index(st.session_state["filter_pillar"])
            except ValueError:
                idx_pillar = 0
            pillar = st.selectbox(
                "Pillar",
                options=options_pillar,
                index=idx_pillar,
                key="tf_pillar",
                help="Filter by benchmark pillar",
            )
            st.session_state["filter_pillar"] = pillar

            year_range = st.slider(
                "Year Range",
                min_value=2018,
                max_value=2026,
                value=st.session_state["filter_year_range"],
                key="tf_year_range",
                help="Filter by data year",
            )
            st.session_state["filter_year_range"] = year_range

    return {
        "department": department if department != "All" else None,
        "industry": industry if industry != "All" else None,
        "company_size": company_size if company_size != "All" else None,
        "region": region if region != "All" else None,
        "year_range": year_range,
        "pillar": pillar if pillar != "All" else None,
    }


