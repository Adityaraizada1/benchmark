"""
Pillar Mapper — maps raw KPIs to the five benchmark pillars.

Pillars:
  1. Speed        — Time-based metrics, velocity, throughput
  2. Quality      — Accuracy, satisfaction, reliability
  3. Efficiency   — Cost optimization, resource utilization, automation
  4. Business Impact — Revenue, growth, ROI, market position
  5. Collaboration — Teamwork, engagement, knowledge sharing
"""

from config.logging_config import setup_logging

logger = setup_logging("processing.pillar_mapper")


# ──────────────────────────────────────────────
# Static KPI → Pillar mapping
# ──────────────────────────────────────────────
KPI_PILLAR_MAP = {
    # ── Speed ──
    "Deployment Frequency": "Speed",
    "Lead Time for Changes": "Speed",
    "Mean Time to Recovery": "Speed",
    "Time to Market": "Speed",
    "Sales Cycle Length": "Speed",
    "Time to Hire": "Speed",
    "Monthly Close Time": "Speed",
    "Contract Turnaround Time": "Speed",
    "First Response Time": "Speed",
    "Incident Response Time": "Speed",
    "Regulatory Response Time": "Speed",
    "Developers Learning New Tech": "Speed",
    "Internet Users (% Population)": "Speed",

    # ── Quality ──
    "Change Failure Rate": "Quality",
    "Test Coverage": "Quality",
    "Bug Density (per KLOC)": "Quality",
    "NPS Score": "Quality",
    "User Retention (30-day)": "Quality",
    "Win Rate": "Quality",
    "Marketing Qualified Lead Rate": "Quality",
    "Customer Satisfaction (CSAT)": "Quality",
    "First Contact Resolution Rate": "Quality",
    "Employee Turnover Rate": "Quality",
    "Compliance Rate": "Quality",
    "Forecast Accuracy": "Quality",
    "Budget Variance": "Quality",
    "SLA Compliance": "Quality",
    "Developer Job Satisfaction": "Quality",
    "Education Expenditure (% GDP)": "Quality",
    "Training Hours per Employee": "Quality",

    # ── Efficiency ──
    "Revenue per Employee": "Efficiency",
    "Cost per Lead": "Efficiency",
    "Customer Acquisition Cost (CAC)": "Efficiency",
    "Cost per Ticket": "Efficiency",
    "Process Automation Rate": "Efficiency",
    "Operational Cost Ratio": "Efficiency",
    "Agent Utilization": "Efficiency",
    "Capacity Utilization": "Efficiency",
    "Cash Conversion Cycle": "Efficiency",
    "Developer Velocity (Story Points/Sprint)": "Efficiency",
    "Sprint Completion Rate": "Efficiency",
    "Offer Acceptance Rate": "Efficiency",
    "Email Open Rate": "Efficiency",
    "Remote Work Adoption": "Efficiency",
    "AI Tool Adoption (Developers)": "Efficiency",
    "Ticket Deflection Rate": "Efficiency",
    "Legal Spend as % Revenue": "Efficiency",
    "R&D Expenditure (% GDP)": "Efficiency",
    "Labor Force Participation Rate": "Efficiency",
    "Ease of Doing Business Score": "Efficiency",
    "Revenue per Rep": "Efficiency",
    "Employment Rate (OECD)": "Efficiency",

    # ── Business Impact ──
    "Revenue Growth": "Business Impact",
    "Quota Attainment": "Business Impact",
    "Conversion Rate": "Business Impact",
    "Feature Adoption Rate": "Business Impact",
    "Product-Market Fit Score": "Business Impact",
    "Gross Margin": "Business Impact",
    "Pipeline Coverage Ratio": "Business Impact",
    "Brand Awareness Score": "Business Impact",
    "Contract Renewal Rate": "Business Impact",
    "IP Portfolio Value Growth": "Business Impact",
    "Median Developer Salary": "Business Impact",
    "GDP per Capita": "Business Impact",
    "GDP per Person Employed": "Business Impact",
    "GDP Growth Rate": "Business Impact",
    "GDP per Capita (OECD)": "Business Impact",

    # ── Collaboration ──
    "Code Review Turnaround": "Collaboration",
    "Content Engagement Rate": "Collaboration",
    "Employee Engagement Score": "Collaboration",
    "Vendor Management Score": "Collaboration",
    "Diversity Ratio": "Collaboration",
    "Open Source Contribution Rate": "Collaboration",
    "GitHub Stars": "Collaboration",
    "GitHub Forks": "Collaboration",
    "GitHub Watchers": "Collaboration",
    "Open Issues": "Collaboration",
    "Repository Size (KB)": "Collaboration",
}

# ──────────────────────────────────────────────
# Keyword-based fallback mapping
# ──────────────────────────────────────────────
PILLAR_KEYWORDS = {
    "Speed": ["time", "speed", "latency", "duration", "frequency", "velocity", "fast", "lead time", "response"],
    "Quality": ["quality", "accuracy", "error", "bug", "defect", "satisfaction", "nps", "compliance", "coverage", "retention"],
    "Efficiency": ["cost", "efficiency", "utilization", "automation", "productivity", "per employee", "ratio", "rate"],
    "Business Impact": ["revenue", "growth", "margin", "roi", "conversion", "market", "gdp", "salary", "profit"],
    "Collaboration": ["collaboration", "engagement", "review", "team", "diversity", "contribution", "fork", "star", "community"],
}


def get_pillar_for_kpi(kpi_name: str, department: str = "") -> str:
    """
    Determine the pillar for a given KPI.

    Priority:
    1. Exact match in KPI_PILLAR_MAP
    2. Keyword-based matching
    3. Default pillar by department
    """
    # 1. Exact match
    if kpi_name in KPI_PILLAR_MAP:
        return KPI_PILLAR_MAP[kpi_name]

    # 2. Keyword matching
    kpi_lower = kpi_name.lower()
    best_match = None
    best_score = 0

    for pillar, keywords in PILLAR_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in kpi_lower)
        if score > best_score:
            best_score = score
            best_match = pillar

    if best_match:
        return best_match

    # 3. Department-based default
    dept_defaults = {
        "Engineering": "Speed",
        "Product": "Business Impact",
        "Sales": "Business Impact",
        "Marketing": "Efficiency",
        "Operations": "Efficiency",
        "Finance": "Business Impact",
        "HR": "Collaboration",
        "Legal": "Quality",
        "Customer Support": "Quality",
    }

    return dept_defaults.get(department, "Efficiency")


def get_all_kpi_mappings() -> dict[str, str]:
    """Return the complete KPI → Pillar mapping dictionary."""
    return KPI_PILLAR_MAP.copy()


def get_kpis_by_pillar(pillar: str) -> list[str]:
    """Get all KPIs mapped to a specific pillar."""
    return [kpi for kpi, p in KPI_PILLAR_MAP.items() if p == pillar]
