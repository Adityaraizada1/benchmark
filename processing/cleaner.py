"""
Data cleaner — deduplication, null handling, type coercion, standardization.

Processes raw benchmark records from all collectors into clean,
canonical records in MongoDB.
"""

from datetime import datetime, timezone
from typing import Optional

from config.logging_config import setup_logging
from config.settings import DEPARTMENTS
from db.mongodb import get_db

logger = setup_logging("processing.cleaner")


def clean_and_store_benchmarks(source_name: Optional[str] = None) -> int:
    """
    Process raw benchmarks → cleaned benchmarks collection in MongoDB.

    Steps:
    1. Fetch raw records
    2. Clean and standardize each record
    3. Deduplicate and store in MongoDB via upsert

    Returns:
        Number of processed records.
    """
    db = get_db()
    processed_count = 0

    try:
        # Fetch raw records
        filter_query = {}
        if source_name:
            source = db.data_sources.find_one({"name": source_name})
            if source:
                filter_query["source_id"] = source["_id"]

        raw_records = list(db.raw_benchmarks.find(filter_query))
        logger.info(f"Processing {len(raw_records)} raw records")

        # Keep track of registered departments and industries to seed metadata collections
        registered_depts = set()
        registered_industries = set()

        for raw in raw_records:
            data = raw.get("raw_data")
            if not isinstance(data, dict):
                continue

            # ── Step 1: Clean and standardize ──
            cleaned = _clean_record(data)
            if cleaned is None:
                continue

            # ── Step 2: Deduplicate (upsert logic in Mongo) ──
            benchmark_filter = {
                "kpi_name": cleaned["kpi_name"],
                "department": cleaned["department"],
                "industry": cleaned["industry"],
                "company_size": cleaned["company_size"],
                "region": cleaned["region"],
                "year": cleaned["year"],
                "quarter": cleaned["quarter"],
                "source_id": raw["source_id"]
            }

            source = db.data_sources.find_one({"_id": raw["source_id"]})
            source_name = source["name"] if source else "Unknown"

            benchmark_update = {
                "$set": {
                    "kpi_value": cleaned["kpi_value"],
                    "unit": cleaned["unit"],
                    "country_code": cleaned["country_code"],
                    "description": cleaned["description"],
                    "is_higher_better": cleaned["is_higher_better"],
                    "source_name": source_name,
                    "updated_at": datetime.now(timezone.utc)
                },
                "$setOnInsert": {
                    "created_at": datetime.now(timezone.utc)
                }
            }

            db.benchmarks.update_one(benchmark_filter, benchmark_update, upsert=True)
            processed_count += 1

            registered_depts.add(cleaned["department"])
            registered_industries.add(cleaned["industry"])

        # Seed metadata collections with found departments and industries
        for dept in registered_depts:
            db.departments.update_one({"name": dept}, {"$set": {"updated_at": datetime.now(timezone.utc)}}, upsert=True)
        for ind in registered_industries:
            db.industries.update_one({"name": ind}, {"$set": {"updated_at": datetime.now(timezone.utc)}}, upsert=True)

        logger.info(f"Cleaned and stored {processed_count} benchmark records")

    except Exception as e:
        logger.error(f"Cleaning failed: {e}", exc_info=True)
        raise

    return processed_count


def _clean_record(data: dict) -> Optional[dict]:
    """Clean a single record — standardize fields, coerce types, validate."""

    # Required fields check
    kpi_name = _clean_string(data.get("kpi_name"))
    if not kpi_name:
        return None

    kpi_value = _to_float(data.get("kpi_value"))
    if kpi_value is None:
        return None

    # Standardize department
    department = _standardize_department(data.get("department", ""))
    if not department:
        return None

    return {
        "kpi_name": kpi_name,
        "kpi_value": kpi_value,
        "unit": _clean_string(data.get("unit")) or "",
        "department": department,
        "industry": _clean_string(data.get("industry")) or "All Industries",
        "company_size": _clean_string(data.get("company_size")),
        "region": _clean_string(data.get("region")) or "Global",
        "country_code": _clean_string(data.get("country_code")),
        "year": _to_int(data.get("year")),
        "quarter": _to_int(data.get("quarter")),
        "description": _clean_string(data.get("description")) or "",
        "is_higher_better": data.get("is_higher_better", True),
    }


def _clean_string(value) -> Optional[str]:
    """Strip and normalize a string value."""
    if value is None:
        return None
    s = str(value).strip()
    return s if s and s.lower() not in ("none", "nan", "null", "n/a") else None


def _to_float(value) -> Optional[float]:
    """Safely convert to float."""
    if value is None:
        return None
    try:
        f = float(value)
        return f if str(f) != "nan" and str(f) != "inf" else None
    except (ValueError, TypeError):
        return None


def _to_int(value) -> Optional[int]:
    """Safely convert to int."""
    if value is None:
        return None
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None


def _standardize_department(dept: str) -> Optional[str]:
    """Map department names to canonical values."""
    if not dept:
        return None

    dept_lower = dept.strip().lower()
    dept_map = {
        "engineering": "Engineering",
        "eng": "Engineering",
        "development": "Engineering",
        "product": "Product",
        "product management": "Product",
        "sales": "Sales",
        "marketing": "Marketing",
        "mktg": "Marketing",
        "operations": "Operations",
        "ops": "Operations",
        "finance": "Finance",
        "accounting": "Finance",
        "hr": "HR",
        "human resources": "HR",
        "people": "HR",
        "legal": "Legal",
        "compliance": "Legal",
        "customer support": "Customer Support",
        "support": "Customer Support",
        "customer success": "Customer Support",
        "cs": "Customer Support",
    }

    return dept_map.get(dept_lower, dept.strip().title() if dept.strip().title() in DEPARTMENTS else None)
