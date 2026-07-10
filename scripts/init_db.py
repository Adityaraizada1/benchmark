"""
Initialize the database — create MongoDB collections, setup indexes, and optionally seed.

Usage:
    python scripts/init_db.py          # Initialize collections & indexes
    python scripts/init_db.py --seed   # Initialize + load seed data
"""

import sys
import os

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.logging_config import setup_logging
from db.mongodb import init_mongodb

logger = setup_logging("scripts.init_db")


def init_database(seed: bool = False):
    """Initialize MongoDB collections and indexes."""
    logger.info("Initializing MongoDB...")
    init_mongodb()
    logger.info("MongoDB collections and indexes initialized successfully.")

    if seed:
        logger.info("Loading seed data...")
        from collectors.seed_data import SeedDataCollector
        from processing.cleaner import clean_and_store_benchmarks
        from processing.normalizer import normalize_all_benchmarks
        from processing.trend_analyzer import create_history_snapshot

        # Run seed collector
        collector = SeedDataCollector()
        result = collector.run()
        logger.info(f"Seed collection: {result}")

        # Clean, normalize, and snapshot
        cleaned = clean_and_store_benchmarks()
        logger.info(f"Cleaned {cleaned} records")

        normalized = normalize_all_benchmarks()
        logger.info(f"Normalized {normalized} scores")

        snapshots = create_history_snapshot()
        logger.info(f"Created {snapshots} historical snapshots")

        logger.info("Seed data loaded successfully!")


if __name__ == "__main__":
    seed_flag = "--seed" in sys.argv
    init_database(seed=seed_flag)
