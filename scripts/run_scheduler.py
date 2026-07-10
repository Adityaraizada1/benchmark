"""
Start the APScheduler daemon for automated data refresh.

Usage:
    python scripts/run_scheduler.py
"""

import sys
import os
import signal
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.logging_config import setup_logging
from config.settings import SCHEDULER_ENABLED
from scheduler.jobs import create_scheduler, list_jobs

logger = setup_logging("scripts.scheduler")


def main():
    if not SCHEDULER_ENABLED:
        logger.warning("Scheduler is disabled (SCHEDULER_ENABLED=false). Exiting.")
        return

    logger.info("Starting Benchmark Intelligence Scheduler...")
    scheduler = create_scheduler()
    scheduler.start()

    # Print registered jobs
    jobs = list_jobs(scheduler)
    logger.info(f"Registered {len(jobs)} jobs:")
    for job in jobs:
        logger.info(f"  • {job['name']} → Next run: {job['next_run']}")

    # Graceful shutdown handler
    def shutdown(signum, frame):
        logger.info("Shutting down scheduler...")
        scheduler.shutdown(wait=False)
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    logger.info("Scheduler running. Press Ctrl+C to stop.")

    # Keep the process alive
    try:
        while True:
            time.sleep(60)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped.")


if __name__ == "__main__":
    main()
