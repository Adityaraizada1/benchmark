"""
MongoDB connection and collection setup for PyMongo.

Handles local database connection, schemas, and indexing.
"""

from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from config.settings import MONGO_URI, MONGO_DB
from config.logging_config import setup_logging
from datetime import datetime, timezone

logger = setup_logging("db.mongodb")

_client = None


def get_mongo_client() -> MongoClient:
    """Return singleton MongoDB client."""
    global _client
    if _client is None:
        try:
            _client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            # Force connection check
            _client.server_info()
            logger.info("Successfully connected to MongoDB server.")
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    return _client


def get_db():
    """Get MongoDB database instance."""
    client = get_mongo_client()
    return client[MONGO_DB]


def init_mongodb():
    """
    Initialize database collections and create required indexes.
    Collections:
      - benchmarks
      - data_sources
      - historical_data
      - kpi_definitions
      - industries
      - departments
      - trend_history
      - raw_benchmarks
    """
    db = get_db()

    # 1. raw_benchmarks
    db.raw_benchmarks.create_index([("source_id", ASCENDING), ("collection_key", ASCENDING)], unique=True)
    db.raw_benchmarks.create_index("collected_at")

    # 2. benchmarks
    db.benchmarks.create_index([
        ("kpi_name", ASCENDING),
        ("department", ASCENDING),
        ("industry", ASCENDING),
        ("company_size", ASCENDING),
        ("region", ASCENDING),
        ("year", ASCENDING),
        ("quarter", ASCENDING),
        ("source_id", ASCENDING)
    ], unique=True, name="uq_benchmark_identity")
    
    db.benchmarks.create_index("department")
    db.benchmarks.create_index("industry")
    db.benchmarks.create_index("year")
    db.benchmarks.create_index("scores.pillar")
    db.benchmarks.create_index("kpi_name")
    db.benchmarks.create_index([("kpi_name", TEXT)])  # text search index

    # 3. data_sources
    db.data_sources.create_index("name", unique=True)

    # 4. kpi_definitions
    db.kpi_definitions.create_index("kpi_name", unique=True)
    db.kpi_definitions.create_index("department")

    # 5. historical_data
    db.historical_data.create_index([("benchmark_id", ASCENDING), ("snapshot_date", DESCENDING)])

    # 6. trend_history
    db.trend_history.create_index([("kpi_name", ASCENDING), ("department", ASCENDING), ("year", ASCENDING)])

    # 7. industries and departments
    db.industries.create_index("name", unique=True)
    db.departments.create_index("name", unique=True)

    logger.info("MongoDB collections and indexes initialized successfully.")
