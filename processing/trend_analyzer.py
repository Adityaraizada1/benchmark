"""
Trend Analyzer — calculates period-over-period changes and stores historical snapshots in MongoDB.
"""

import uuid
from datetime import datetime, timezone
from config.logging_config import setup_logging
from db.mongodb import get_db

logger = setup_logging("processing.trend_analyzer")


def create_history_snapshot() -> int:
    """
    Capture a point-in-time snapshot of all benchmarks and their scores in historical_data.
    This is called at the end of each pipeline run.

    Returns:
        Number of history records created.
    """
    db = get_db()
    count = 0
    run_id = uuid.uuid4().hex[:12]
    snapshot_date = datetime.now(timezone.utc)

    try:
        # Fetch benchmarks that have normalized scores embedded
        benchmarks = list(db.benchmarks.find({"scores.normalized_score": {"$exists": True}}))

        history_records = []
        for bm in benchmarks:
            history_records.append({
                "benchmark_id": bm["_id"],
                "kpi_name": bm.get("kpi_name"),
                "department": bm.get("department"),
                "industry": bm.get("industry"),
                "kpi_value": bm.get("kpi_value"),
                "normalized_score": bm["scores"].get("normalized_score"),
                "pillar": bm["scores"].get("pillar"),
                "snapshot_date": snapshot_date,
                "pipeline_run_id": run_id,
            })

        if history_records:
            res = db.historical_data.insert_many(history_records)
            count = len(res.inserted_ids)

        logger.info(f"Created {count} history snapshots in MongoDB (run_id={run_id})")

    except Exception as e:
        logger.error(f"History snapshot failed: {e}", exc_info=True)
        raise

    return count


def calculate_trends(kpi_name: str, department: str = None) -> list[dict]:
    """
    Calculate year-over-year trends for a given KPI.

    Returns:
        List of dicts with year, value, score, and yoy_change fields.
    """
    db = get_db()

    try:
        match_stage = {
            "kpi_name": kpi_name,
            "year": {"$ne": None},
            "scores.normalized_score": {"$exists": True}
        }
        if department:
            match_stage["department"] = department

        pipeline = [
            {"$match": match_stage},
            {
                "$group": {
                    "_id": "$year",
                    "avg_value": {"$avg": "$kpi_value"},
                    "avg_score": {"$avg": "$scores.normalized_score"}
                }
            },
            {"$sort": {"_id": 1}}
        ]

        results = list(db.benchmarks.aggregate(pipeline))

        trends = []
        prev_value = None

        for row in results:
            year = row["_id"]
            avg_value = row["avg_value"]
            avg_score = row["avg_score"]
            yoy_change = None

            if prev_value is not None and prev_value != 0:
                yoy_change = round(((avg_value - prev_value) / abs(prev_value)) * 100, 2)

            trends.append({
                "year": year,
                "avg_value": round(avg_value, 2),
                "avg_score": round(avg_score, 2),
                "yoy_change_pct": yoy_change,
            })
            prev_value = avg_value

        return trends

    except Exception as e:
        logger.error(f"Failed to calculate trends for {kpi_name}: {e}")
        return []


def get_department_summary(department: str, year: int = None) -> dict:
    """
    Get aggregate pillar scores for a department.

    Returns:
        Dict with pillar → average_score mapping.
    """
    db = get_db()

    try:
        match_stage = {
            "department": department,
            "scores.pillar": {"$exists": True},
            "scores.normalized_score": {"$exists": True}
        }
        if year:
            match_stage["year"] = year

        pipeline = [
            {"$match": match_stage},
            {
                "$group": {
                    "_id": "$scores.pillar",
                    "avg_score": {"$avg": "$scores.normalized_score"},
                    "count": {"$sum": 1}
                }
            }
        ]

        results = list(db.benchmarks.aggregate(pipeline))

        return {
            row["_id"]: {
                "avg_score": round(row["avg_score"], 2),
                "benchmark_count": row["count"],
            }
            for row in results
        }

    except Exception as e:
        logger.error(f"Failed to get department summary for {department}: {e}")
        return {}
