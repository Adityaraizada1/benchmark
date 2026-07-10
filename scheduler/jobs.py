"""
Scheduler — APScheduler-based job orchestration for automated data refresh.

Runs collectors on configurable daily/weekly schedules with
persistent MongoDB job storage and overlap prevention.
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.mongodb import MongoDBJobStore
from apscheduler.executors.pool import ThreadPoolExecutor

from config.logging_config import setup_logging
from config.settings import (
    MONGO_DB,
    DAILY_REFRESH_HOUR,
    WEEKLY_REFRESH_DAY,
    WEEKLY_REFRESH_HOUR,
)
from db.mongodb import get_mongo_client

logger = setup_logging("scheduler")


def _run_daily_collectors():
    """Run fast, daily collectors."""
    logger.info("═══ Daily collection started ═══")
    from scripts.run_pipeline import run_pipeline
    run_pipeline(sources=["seed", "github"])
    logger.info("═══ Daily collection complete ═══")


def _run_weekly_collectors():
    """Run slower, API-based weekly collectors."""
    logger.info("═══ Weekly collection started ═══")
    from scripts.run_pipeline import run_pipeline
    run_pipeline(sources=["world_bank", "oecd", "stackoverflow", "seed"])
    logger.info("═══ Weekly collection complete ═══")


def create_scheduler() -> BackgroundScheduler:
    """
    Create and configure the APScheduler instance.

    Jobs:
    - daily_refresh: Runs at DAILY_REFRESH_HOUR (default 2 AM)
    - weekly_refresh: Runs at WEEKLY_REFRESH_HOUR on WEEKLY_REFRESH_DAY (default Sunday 3 AM)
    """
    client = get_mongo_client()
    jobstores = {
        "default": MongoDBJobStore(client=client, database=MONGO_DB, collection="scheduler_jobs"),
    }
    executors = {
        "default": ThreadPoolExecutor(max_workers=2),
    }
    job_defaults = {
        "coalesce": True,           # Merge missed runs into one
        "max_instances": 1,          # No overlapping runs
        "misfire_grace_time": 3600,  # 1 hour grace for missed jobs
    }

    scheduler = BackgroundScheduler(
        jobstores=jobstores,
        executors=executors,
        job_defaults=job_defaults,
    )

    # ── Daily Job ──
    scheduler.add_job(
        _run_daily_collectors,
        "cron",
        hour=DAILY_REFRESH_HOUR,
        minute=0,
        id="daily_refresh",
        name="Daily Data Refresh",
        replace_existing=True,
    )
    logger.info(f"Scheduled daily refresh at {DAILY_REFRESH_HOUR:02d}:00")

    # ── Weekly Job ──
    scheduler.add_job(
        _run_weekly_collectors,
        "cron",
        day_of_week=WEEKLY_REFRESH_DAY,
        hour=WEEKLY_REFRESH_HOUR,
        minute=0,
        id="weekly_refresh",
        name="Weekly Data Refresh",
        replace_existing=True,
    )
    logger.info(f"Scheduled weekly refresh on {WEEKLY_REFRESH_DAY} at {WEEKLY_REFRESH_HOUR:02d}:00")

    return scheduler


def list_jobs(scheduler: BackgroundScheduler) -> list[dict]:
    """Get info about all scheduled jobs."""
    jobs = []
    for job in scheduler.get_jobs():
        jobs.append({
            "id": job.id,
            "name": job.name,
            "next_run": str(job.next_run_time),
            "trigger": str(job.trigger),
        })
    return jobs
