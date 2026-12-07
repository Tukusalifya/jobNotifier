import logging
import time
import traceback

from uuid import uuid4

from jobnotifier.normalizer import normalize_category
from jobnotifier.services.email_service import Notifier
from jobnotifier.helpers.user_manager import UserManager
from jobnotifier.config.logging_config import logging_config
from jobnotifier.scrapers.gozambiajobs import GoZambiaScraper
from jobnotifier.scrapers.jobwebzambia import JobWebaZambiaScraper
from jobnotifier.config.constants import JOBWEBZAMBIA_NAME, GOZAMBIAJOBS_NAME
from jobnotifier.helpers.filters import filter_by_date, filter_by_location, filter_by_jobtype
from jobnotifier.database.database_functions import (init_db, save_job, get_pending_notifications,
                                                     mark_as_notified, collect_categories, save_logs)

logger = logging_config(__name__, level=logging.DEBUG)


def main() -> None:
    db_logs = []
    run_id = uuid4().hex

    def record(level, message, exc=None):
        db_logs.append({"level": level, "logger_name": __name__, "message": message,
                        "module": __name__, "run_id": run_id,
                        "exception": traceback.format_exc() if exc else None})

    logger.info("Job Notifier starting up...")
    record("INFO", "Job notifier run started")

    init_db()

    user_manager = UserManager()
    users = user_manager.get_users()
    categories = collect_categories(users=users)
    
    # Instantiate scrapers
    scrapers = [
        GoZambiaScraper(categories[GOZAMBIAJOBS_NAME]), JobWebaZambiaScraper(categories[JOBWEBZAMBIA_NAME])
    ]
    
    # Collect jobs from all sources
    raw_jobs = []
    for scraper in scrapers:
        try:
            listings = scraper.scrape()
            raw_jobs.extend(listings)
        except Exception as e:
            logger.error(f"running scraper {scraper.source_name}: {e}")
            record("ERROR", f"Scraper {scraper.source_name} failed: {e}", exc=True)
            continue

    # Filters
    filtered_jobs = filter_by_date(jobs=raw_jobs)
    filtered_jobs = filter_by_location(jobs=filtered_jobs, users=users)
    filtered_jobs = filter_by_jobtype(jobs=filtered_jobs, users=users)

    # Normalize categories
    new_jobs_saved = []
    for job in filtered_jobs:
        normalized = normalize_category(
            raw_category=job.category,
            source_site=job.source
        )
        job.normalized_category = normalized

        is_new = save_job(job)
        if is_new:
            new_jobs_saved.append(job)

    logger.info(f"Processed {len(raw_jobs)} total listings. Saved {len(new_jobs_saved)} new matching jobs.")
    record("INFO", f"Scraping completed: {len(raw_jobs)} fetched; {len(new_jobs_saved)} new jobs saved")

    # Retrieve all pending notifications (including older unsent ones)
    pending_jobs = get_pending_notifications()

    # Send email notification
    try:
        notifier = Notifier()
        for user in users:
            selected_jobs = [
                job for job in pending_jobs
                if (
                        user.job_category.lower() in job.normalized_category.lower()
                        and (
                                user.job_type == "all"
                                or user.job_type.lower() in job.type.lower()
                        )
                        and (
                                user.target_location == "all"
                                or user.target_location.lower() in job.location.lower()
                        )
                )
            ]
            notifier.send_job_alerts(jobs=selected_jobs, email=user.email)
            # Mark these jobs as notified
            job_ids = [job.id for job in selected_jobs if job.id is not None]
            mark_as_notified(job_ids)
            logger.info(f"Successfully notified {user.email} of {len(selected_jobs)} jobs.")
            record("INFO", f"Notification sent to {user.email}: {len(selected_jobs)} jobs")

    except Exception as e:
        logger.critical(f"Failed to send email notifications: {e}")
        record("ERROR", f"Email notification failed: {e}", exc=True)

    logger.info("Job Notifier run completed successfully.")
    record("INFO", "Job notifier run completed")
    try:
        save_logs(db_logs)
    except Exception:
        logger.exception("Could not persist run logs")


if __name__ == "__main__":
    main()
