"""
Abstract base class for all data collectors using MongoDB.

Every collector implements collect() → validate() → save() with built-in
retry logic, rate limiting, and structured logging.
"""

import hashlib
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any

from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import requests

from config.logging_config import setup_logging
from db.mongodb import get_db


class BaseCollector(ABC):
    """Base class for all benchmark data collectors."""

    # Subclasses must set these
    SOURCE_NAME: str = ""
    SOURCE_TYPE: str = "api"  # api, csv, scrape
    SOURCE_URL: str = ""
    SOURCE_DESCRIPTION: str = ""
    REFRESH_SCHEDULE: str = "weekly"

    def __init__(self):
        self.logger = setup_logging(f"collector.{self.SOURCE_NAME}")
        self._db = None

    @property
    def db(self):
        if self._db is None:
            self._db = get_db()
        return self._db

    def get_or_create_source(self) -> dict:
        """Register this collector as a data source, or fetch existing record."""
        source = self.db.data_sources.find_one({"name": self.SOURCE_NAME})
        if source is None:
            source = {
                "name": self.SOURCE_NAME,
                "source_type": self.SOURCE_TYPE,
                "url": self.SOURCE_URL,
                "description": self.SOURCE_DESCRIPTION,
                "refresh_schedule": self.REFRESH_SCHEDULE,
                "is_active": True,
                "record_count": 0,
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc),
            }
            res = self.db.data_sources.insert_one(source)
            source["_id"] = res.inserted_id
            self.logger.info(f"Registered new data source: {self.SOURCE_NAME}")
        return source

    @abstractmethod
    def collect(self) -> list[dict]:
        """Fetch raw data from the source. Must be implemented by subclasses."""
        ...

    def validate(self, records: list[dict]) -> list[dict]:
        """Basic validation — remove records with missing critical fields."""
        valid = []
        for rec in records:
            if rec.get("kpi_name") and rec.get("kpi_value") is not None:
                valid.append(rec)
            else:
                self.logger.warning(f"Dropped invalid record: {rec.get('kpi_name', 'UNKNOWN')}")
        self.logger.info(f"Validation: {len(valid)}/{len(records)} records passed")
        return valid

    def _make_collection_key(self, record: dict) -> str:
        """Generate a dedup key from the record's identifying fields."""
        key_parts = [
            self.SOURCE_NAME,
            str(record.get("kpi_name", "")),
            str(record.get("year", "")),
            str(record.get("region", "")),
            str(record.get("department", "")),
            str(record.get("industry", "")),
        ]
        key_string = "|".join(key_parts)
        return hashlib.sha256(key_string.encode()).hexdigest()[:32]

    def save_raw(self, records: list[dict], source: dict) -> int:
        """Persist raw records to the raw_benchmarks collection, deduplicating by key."""
        saved_count = 0
        for record in records:
            collection_key = self._make_collection_key(record)

            existing = self.db.raw_benchmarks.find_one({
                "source_id": source["_id"],
                "collection_key": collection_key
            })
            if existing:
                continue

            raw = {
                "source_id": source["_id"],
                "raw_data": record,
                "collection_key": collection_key,
                "collected_at": datetime.now(timezone.utc)
            }
            self.db.raw_benchmarks.insert_one(raw)
            saved_count += 1

        self.logger.info(f"Saved {saved_count} new raw records (skipped {len(records) - saved_count} dupes)")
        return saved_count

    def run(self) -> dict[str, Any]:
        """Full pipeline: register source → collect → validate → save."""
        source = self.get_or_create_source()
        result = {"source": self.SOURCE_NAME, "status": "error", "records": 0}

        try:
            self.logger.info(f"Starting collection: {self.SOURCE_NAME}")
            raw_data = self.collect()
            valid_data = self.validate(raw_data)
            saved = self.save_raw(valid_data, source)

            updates = {
                "last_run_at": datetime.now(timezone.utc),
                "last_run_status": "success",
                "last_run_message": f"Collected {len(valid_data)} records, saved {saved} new",
                "record_count": (source.get("record_count") or 0) + saved,
                "updated_at": datetime.now(timezone.utc)
            }
            self.db.data_sources.update_one({"_id": source["_id"]}, {"$set": updates})

            result["status"] = "success"
            result["records"] = saved
            result["total_valid"] = len(valid_data)
            self.logger.info(f"Collection complete: {saved} new records saved")

        except Exception as e:
            self.logger.error(f"Collection failed: {e}", exc_info=True)
            updates = {
                "last_run_at": datetime.now(timezone.utc),
                "last_run_status": "error",
                "last_run_message": str(e)[:500],
                "updated_at": datetime.now(timezone.utc)
            }
            self.db.data_sources.update_one({"_id": source["_id"]}, {"$set": updates})
            result["error"] = str(e)

        return result

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((requests.ConnectionError, requests.Timeout)),
    )
    def _fetch_url(self, url: str, params: dict = None, headers: dict = None) -> requests.Response:
        """HTTP GET with retry logic for transient failures."""
        self.logger.debug(f"Fetching: {url}")
        resp = requests.get(url, params=params, headers=headers, timeout=30)
        resp.raise_for_status()
        return resp
