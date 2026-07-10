"""
KPI Normalizer — converts raw KPI values to 0–100 scores in MongoDB.

Supports min-max scaling with configurable bounds and directionality.
Scores are embedded directly inside benchmark documents.
"""

from typing import Optional
from config.logging_config import setup_logging
from db.mongodb import get_db

logger = setup_logging("processing.normalizer")

# ──────────────────────────────────────────────
# Normalization bounds — override auto-detected min/max
# Key: kpi_name → (min, max, higher_is_better)
# ──────────────────────────────────────────────
KPI_BOUNDS = {
    # Engineering
    "Deployment Frequency": (0, 30, True),
    "Lead Time for Changes": (0, 336, False),  # hours (0 to 2 weeks)
    "Change Failure Rate": (0, 30, False),
    "Mean Time to Recovery": (0, 48, False),
    "Test Coverage": (0, 100, True),
    "Bug Density (per KLOC)": (0, 15, False),
    "Code Review Turnaround": (0, 48, False),
    "Developer Velocity (Story Points/Sprint)": (0, 50, True),

    # Sales
    "Sales Cycle Length": (0, 180, False),
    "Win Rate": (0, 100, True),
    "Revenue per Rep": (0, 2000000, True),
    "Customer Acquisition Cost (CAC)": (0, 5000, False),
    "Quota Attainment": (0, 100, True),

    # Marketing
    "Cost per Lead": (0, 1000, False),
    "Conversion Rate": (0, 15, True),
    "Email Open Rate": (0, 50, True),

    # Product
    "NPS Score": (-100, 100, True),
    "Feature Adoption Rate": (0, 100, True),
    "Sprint Completion Rate": (0, 100, True),
    "User Retention (30-day)": (0, 100, True),

    # HR
    "Time to Hire": (0, 120, False),
    "Employee Turnover Rate": (0, 40, False),
    "Employee Engagement Score": (0, 100, True),
    "Offer Acceptance Rate": (0, 100, True),

    # Finance
    "Revenue per Employee": (0, 1000000, True),
    "Gross Margin": (0, 100, True),
    "Forecast Accuracy": (0, 100, True),
    "Monthly Close Time": (0, 30, False),

    # Operations
    "Process Automation Rate": (0, 100, True),
    "SLA Compliance": (0, 100, True),
    "Incident Response Time": (0, 120, False),

    # Customer Support
    "First Response Time": (0, 480, False),  # minutes (0 to 8 hours)
    "First Contact Resolution Rate": (0, 100, True),
    "Customer Satisfaction (CSAT)": (0, 100, True),
    "Cost per Ticket": (0, 100, False),

    # Legal
    "Compliance Rate": (0, 100, True),
    "Contract Turnaround Time": (0, 60, False),

    # Developer Survey
    "Developer Job Satisfaction": (0, 100, True),
    "Median Developer Salary": (0, 300000, True),
    "AI Tool Adoption (Developers)": (0, 100, True),

    # GitHub
    "GitHub Stars": (0, 250000, True),
    "Open Issues": (0, 50000, False),
    "GitHub Forks": (0, 100000, True),
}


def normalize_score(
    value: float,
    kpi_name: str,
    is_higher_better: bool = True,
    min_val: Optional[float] = None,
    max_val: Optional[float] = None,
) -> tuple[float, float, float]:
    """
    Normalize a KPI value to a 0–100 score.

    Returns:
        (normalized_score, min_used, max_used)
    """
    # Use predefined bounds or fall back to provided/auto bounds
    if kpi_name in KPI_BOUNDS:
        bounds = KPI_BOUNDS[kpi_name]
        min_val = bounds[0]
        max_val = bounds[1]
        is_higher_better = bounds[2]
    else:
        min_val = min_val if min_val is not None else 0
        max_val = max_val if max_val is not None else value * 2

    # Prevent division by zero
    if max_val == min_val:
        return 50.0, min_val, max_val

    # Clamp value to bounds
    clamped = max(min_val, min(max_val, value))

    # Normalize
    if is_higher_better:
        score = ((clamped - min_val) / (max_val - min_val)) * 100
    else:
        score = (1 - (clamped - min_val) / (max_val - min_val)) * 100

    return round(max(0, min(100, score)), 2), min_val, max_val


def normalize_all_benchmarks() -> int:
    """
    Normalize all benchmarks in MongoDB and embed scores.

    Returns:
        Number of scores updated.
    """
    db = get_db()
    count = 0

    try:
        benchmarks = list(db.benchmarks.find({}))
        logger.info(f"Normalizing {len(benchmarks)} benchmarks")

        # Cache min/max values for non-predefined KPIs to save aggregation queries
        kpi_min_max_cache = {}

        for bm in benchmarks:
            value = bm.get("kpi_value")
            if value is None:
                continue

            kpi_name = bm.get("kpi_name")

            # Auto-detect min/max from data if not in KPI_BOUNDS
            auto_min, auto_max = None, None
            if kpi_name not in KPI_BOUNDS:
                if kpi_name not in kpi_min_max_cache:
                    min_max_cursor = db.benchmarks.aggregate([
                        {"$match": {"kpi_name": kpi_name}},
                        {"$group": {
                            "_id": None,
                            "min_val": {"$min": "$kpi_value"},
                            "max_val": {"$max": "$kpi_value"}
                        }}
                    ])
                    min_max_list = list(min_max_cursor)
                    if min_max_list:
                        kpi_min_max_cache[kpi_name] = (
                            min_max_list[0].get("min_val"),
                            min_max_list[0].get("max_val")
                        )
                    else:
                        kpi_min_max_cache[kpi_name] = (0.0, value * 2)

                auto_min, auto_max = kpi_min_max_cache[kpi_name]

            # Get pillar from the pillar mapper
            from processing.pillar_mapper import get_pillar_for_kpi
            pillar = get_pillar_for_kpi(kpi_name, bm.get("department", ""))

            is_higher = bm.get("is_higher_better", True)
            score, min_used, max_used = normalize_score(
                value,
                kpi_name,
                is_higher,
                auto_min,
                auto_max,
            )

            # Embed scores inside the benchmarks document
            db.benchmarks.update_one(
                {"_id": bm["_id"]},
                {
                    "$set": {
                        "scores": {
                            "pillar": pillar,
                            "normalized_score": score,
                            "min_value": min_used,
                            "max_value": max_used
                        }
                    }
                }
            )

            # Insert/update KPI definition centrally
            db.kpi_definitions.update_one(
                {"kpi_name": kpi_name},
                {
                    "$set": {
                        "department": bm.get("department"),
                        "unit": bm.get("unit"),
                        "default_pillar": pillar,
                        "is_higher_better": is_higher,
                        "min_bound": min_used,
                        "max_bound": max_used,
                    }
                },
                upsert=True
            )

            count += 1

        logger.info(f"Normalized and embedded {count} benchmark scores")

    except Exception as e:
        logger.error(f"Normalization failed: {e}", exc_info=True)
        raise

    return count
