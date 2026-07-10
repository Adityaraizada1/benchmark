"""
Run the full data pipeline — collect, clean, normalize, snapshot, and generate local insights in MongoDB.

Usage:
    python scripts/run_pipeline.py                    # Run all sources
    python scripts/run_pipeline.py --sources seed github  # Run specific sources
"""

import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.logging_config import setup_logging
from db.mongodb import init_mongodb

logger = setup_logging("scripts.pipeline")

# Collector registry
COLLECTOR_MAP = {
    "seed": "collectors.seed_data.SeedDataCollector",
    "world_bank": "collectors.world_bank.WorldBankCollector",
    "oecd": "collectors.oecd.OECDCollector",
    "github": "collectors.github_stats.GitHubCollector",
    "stackoverflow": "collectors.stackoverflow.StackOverflowCollector",
}


def _import_collector(dotted_path: str):
    """Dynamically import a collector class."""
    module_path, class_name = dotted_path.rsplit(".", 1)
    import importlib
    module = importlib.import_module(module_path)
    return getattr(module, class_name)


def run_pipeline(sources: list[str] = None):
    """
    Execute the MongoDB ETL pipeline.

    Steps:
    1. Ensure MongoDB collections/indexes are initialized
    2. Run selected collectors
    3. Clean raw collection data and upsert benchmarks
    4. Normalize benchmark score properties
    5. Save time-series points to trend history
    """
    start_time = time.time()

    # Step 0: Ensure database indexes are set
    init_mongodb()

    # Step 1: Collect
    sources = sources or list(COLLECTOR_MAP.keys())
    results = []

    logger.info(f"╔══════════════════════════════════════════╗")
    logger.info(f"║  Pipeline Starting — {len(sources)} sources          ║")
    logger.info(f"╚══════════════════════════════════════════╝")

    for source_key in sources:
        if source_key not in COLLECTOR_MAP:
            logger.warning(f"Unknown source: {source_key}")
            continue

        try:
            CollectorClass = _import_collector(COLLECTOR_MAP[source_key])
            collector = CollectorClass()
            result = collector.run()
            results.append(result)
            logger.info(f"  ✓ {result['source']}: {result.get('records', 0)} new records")
        except Exception as e:
            logger.error(f"  ✗ {source_key}: {e}")
            results.append({"source": source_key, "status": "error", "error": str(e)})

    # Step 2: Clean
    logger.info("─── Cleaning & deduplicating ───")
    from processing.cleaner import clean_and_store_benchmarks
    cleaned = clean_and_store_benchmarks()
    logger.info(f"  Cleaned: {cleaned} benchmark records")

    # Step 3: Normalize
    logger.info("─── Normalizing scores ───")
    from processing.normalizer import normalize_all_benchmarks
    normalized = normalize_all_benchmarks()
    logger.info(f"  Normalized: {normalized} scores")

    # Step 4: History snapshot
    logger.info("─── Creating history snapshot ───")
    from processing.trend_analyzer import create_history_snapshot
    snapshots = create_history_snapshot()
    logger.info(f"  Snapshots: {snapshots} records")

    elapsed = time.time() - start_time
    logger.info(f"╔══════════════════════════════════════════╗")
    logger.info(f"║  Pipeline Complete — {elapsed:.1f}s               ║")
    logger.info(f"╚══════════════════════════════════════════╝")

    return {
        "collectors": results,
        "cleaned": cleaned,
        "normalized": normalized,
        "snapshots": snapshots,
        "elapsed_seconds": round(elapsed, 2),
    }


if __name__ == "__main__":
    # Parse --sources flag
    if "--sources" in sys.argv:
        idx = sys.argv.index("--sources")
        sources = sys.argv[idx + 1:]
    else:
        sources = None

    run_pipeline(sources=sources)
