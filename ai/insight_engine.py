"""
Local Rule-Based Insight Engine.

Performs statistical analysis, detects anomalies, calculates trends,
compares values with industry medians/percentiles, and formats human-readable
insights using rule-based templates.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timezone
from db.mongodb import get_db
from config.logging_config import setup_logging

logger = setup_logging("ai.insight_engine")


def detect_anomalies(kpi_name: str, department: str) -> list[dict]:
    """
    Detect statistical anomalies in historical benchmark values for a given KPI.
    Uses Z-Score and IQR methods.
    """
    db = get_db()
    cursor = db.benchmarks.find({"kpi_name": kpi_name, "department": department, "kpi_value": {"$ne": None}})
    data = list(cursor)

    if len(data) < 5:  # Need sufficient data points for statistical significance
        return []

    df = pd.DataFrame(data)
    values = df["kpi_value"].astype(float).values

    # Z-Score method
    mean = np.mean(values)
    std = np.std(values)
    z_scores = (values - mean) / std if std > 0 else np.zeros_like(values)

    # IQR method
    q1 = np.percentile(values, 25)
    q3 = np.percentile(values, 75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    anomalies = []
    for idx, row in df.iterrows():
        val = float(row["kpi_value"])
        z = z_scores[idx]
        is_z_anomaly = abs(z) > 2.0
        is_iqr_anomaly = val < lower_bound or val > upper_bound

        if is_z_anomaly or is_iqr_anomaly:
            anomalies.append({
                "benchmark_id": row["_id"],
                "kpi_name": kpi_name,
                "value": val,
                "year": row.get("year"),
                "region": row.get("region", "Global"),
                "industry": row.get("industry", "All"),
                "company_size": row.get("company_size", "All"),
                "mean": round(mean, 2),
                "std": round(std, 2),
                "z_score": round(z, 2),
                "iqr_bounds": (round(lower_bound, 2), round(upper_bound, 2)),
                "type": "Spike" if val > mean else "Dip"
            })

    return anomalies


def calculate_kpi_growth(kpi_name: str, department: str) -> list[dict]:
    """
    Calculate QoQ/YoY improvements and declines for a KPI.
    """
    db = get_db()
    cursor = db.benchmarks.find({
        "kpi_name": kpi_name,
        "department": department,
        "year": {"$ne": None}
    }).sort([("year", 1), ("quarter", 1)])
    data = list(cursor)

    if len(data) < 2:
        return []

    growth_records = []
    for i in range(1, len(data)):
        prev = data[i - 1]
        curr = data[i]

        prev_val = prev.get("kpi_value")
        curr_val = curr.get("kpi_value")

        if prev_val is None or curr_val is None or prev_val == 0:
            continue

        pct_change = ((curr_val - prev_val) / abs(prev_val)) * 100
        direction = "increased" if pct_change >= 0 else "declined"

        growth_records.append({
            "kpi_name": kpi_name,
            "prev_val": prev_val,
            "curr_val": curr_val,
            "prev_period": f"{prev.get('year')} Q{prev.get('quarter')}" if prev.get("quarter") else str(prev.get("year")),
            "curr_period": f"{curr.get('year')} Q{curr.get('quarter')}" if curr.get("quarter") else str(curr.get("year")),
            "pct_change": round(pct_change, 2),
            "direction": direction,
            "is_improvement": (pct_change >= 0) == curr.get("is_higher_better", True)
        })

    return growth_records


def generate_deterministic_insights(department: str, industry: str = None) -> list[dict]:
    """
    Generate clean, rule-based natural language insights directly from local data.
    """
    db = get_db()
    query = {"department": department}
    if industry and industry != "All Industries":
        query["industry"] = industry

    benchmarks = list(db.benchmarks.find(query).sort([("year", -1)]))
    if not benchmarks:
        return []

    insights = []
    kpis_tracked = set(bm["kpi_name"] for bm in benchmarks)

    # 1. Generate Trend & Growth insights
    for kpi in kpis_tracked:
        growth = calculate_kpi_growth(kpi, department)
        if growth:
            latest = growth[-1]
            change_label = "increased" if latest["pct_change"] >= 0 else "declined"
            action_label = "improvement" if latest["is_improvement"] else "decline"
            text = (
                f"{department} {latest['kpi_name']} {change_label} "
                f"by {abs(latest['pct_change'])}% compared to previous period "
                f"({latest['prev_period']} vs {latest['curr_period']})."
            )
            insights.append({
                "type": f"Trend ({action_label.title()})",
                "text": text,
                "kpi_name": kpi,
                "pillar": db.kpi_definitions.find_one({"kpi_name": kpi}, {"default_pillar": 1}) or "Efficiency",
                "supporting_data": latest
            })

    # 2. Median comparisons and Percentile rankings
    # Let's group all benchmarks by KPI to find global medians
    for kpi in kpis_tracked:
        kpi_values = [b["kpi_value"] for b in benchmarks if b["kpi_name"] == kpi and b["kpi_value"] is not None]
        if not kpi_values:
            continue

        median_val = np.median(kpi_values)

        # Get latest benchmark record for this KPI
        latest_record = next(b for b in benchmarks if b["kpi_name"] == kpi)
        val = latest_record["kpi_value"]
        is_higher_better = latest_record.get("is_higher_better", True)

        # Compare against median
        if val > median_val:
            comparison = "above" if is_higher_better else "below"
            pillar = latest_record.get("scores", {}).get("pillar", "Efficiency")
            text = f"{department} {kpi} ({val} {latest_record.get('unit', '')}) is {comparison} the industry median ({round(median_val, 2)})."
            insights.append({
                "type": "Comparison",
                "text": text,
                "kpi_name": kpi,
                "pillar": pillar,
                "supporting_data": {
                    "value": val,
                    "median": round(median_val, 2),
                    "unit": latest_record.get("unit", ""),
                    "is_higher_better": is_higher_better
                }
            })

        # Calculate percentile rank in historical dataset
        all_hist = list(db.benchmarks.find({"kpi_name": kpi, "kpi_value": {"$ne": None}}))
        if len(all_hist) >= 5:
            hist_vals = sorted([h["kpi_value"] for h in all_hist])
            from scipy.stats import percentofscore
            rank = percentofscore(hist_vals, val)

            # If it ranks in top/bottom 15%
            # If higher is better, top 15% is rank >= 85
            # If lower is better, top 15% is rank <= 15
            is_top_performer = (rank >= 85 and is_higher_better) or (rank <= 15 and not is_higher_better)

            if is_top_performer:
                top_pct = 100 - rank if is_higher_better else rank
                top_pct = max(1.0, round(top_pct, 1))
                pillar = latest_record.get("scores", {}).get("pillar", "Efficiency")
                text = f"{department} {kpi} ranks in the top {top_pct}% of historical records."
                insights.append({
                    "type": "Top Performer",
                    "text": text,
                    "kpi_name": kpi,
                    "pillar": pillar,
                    "supporting_data": {
                        "value": val,
                        "percentile_rank": rank,
                        "records_count": len(all_hist)
                    }
                })

        # 3. Anomaly detection alerts
        anomalies = detect_anomalies(kpi, department)
        if anomalies:
            latest_anomaly = anomalies[-1]
            if latest_anomaly["year"] == latest_record.get("year"):
                pillar = latest_record.get("scores", {}).get("pillar", "Efficiency")
                text = (
                    f"⚠️ Anomaly Detected: {department} {kpi} had a significant {latest_anomaly['type'].lower()} "
                    f"to {latest_anomaly['value']} (Historical Mean: {latest_anomaly['mean']}, Z-Score: {latest_anomaly['z_score']})."
                )
                insights.append({
                    "type": "Anomaly Alert",
                    "text": text,
                    "kpi_name": kpi,
                    "pillar": pillar,
                    "supporting_data": latest_anomaly
                })

    return insights
