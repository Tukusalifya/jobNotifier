import re
import hashlib
import logging

from typing import List, Optional
from sqlalchemy.exc import IntegrityError
from sqlalchemy import delete, select, update

from jobnotifier.models.job import Job
from jobnotifier.models.user import User
from jobnotifier.database.connection import SessionLocal, engine
from jobnotifier.normalizer.normalizer import collect_category_key
from jobnotifier.config.constants import GOZAMBIAJOBS_NAME, JOBWEBZAMBIA_NAME
from jobnotifier.database.entities import Base, JobRecord, LogRecord, UserRecord

logger = logging.getLogger(__name__)


def init_db() -> None:
    """Create tables for local development; deployed environments use Alembic."""
    Base.metadata.create_all(bind=engine)


def normalize_text(text: Optional[str]) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower()) if text else ""


def compute_content_hash(title: str, company: str) -> str:
    combined = f"{normalize_text(title)}|{normalize_text(company)}"
    return hashlib.sha256(combined.encode("utf-8")).hexdigest()


def is_duplicate(content_hash: str) -> bool:
    with SessionLocal() as session:
        return session.scalar(select(JobRecord.id).where(JobRecord.content_hash == content_hash)) is not None


def save_job(job: Job) -> bool:
    """Insert a listing unless its normalized title/company hash already exists."""
    record = JobRecord(
        content_hash=compute_content_hash(job.title, job.company),
        title=job.title, company=job.company, job_type=job.type, location=job.location,
        url=job.url, source_site=job.source, raw_category=job.category,
        normalized_category=job.normalized_category, posted_date=job.posted_date,
        scraped_at=job.scraped_at, notified=False,
    )
    try:
        with SessionLocal.begin() as session:
            session.add(record)
        job.id = record.id
        return True
    except IntegrityError:
        logger.info("Duplicate job skipped: %s", record.content_hash)
        return False


def get_pending_notifications() -> List[Job]:
    with SessionLocal() as session:
        records = session.scalars(select(JobRecord).where(JobRecord.notified.is_(False))).all()
        return [Job(
            title=r.title, company=r.company, location=r.location or "", category=r.raw_category or "",
            url=r.url or "", type=r.job_type, source=r.source_site, id=r.id,
            normalized_category=r.normalized_category, posted_date=r.posted_date,
            scraped_at=r.scraped_at if r.scraped_at else "",
        ) for r in records]


def mark_as_notified(job_ids: List[int]) -> None:
    if not job_ids:
        return
    with SessionLocal.begin() as session:
        session.execute(update(JobRecord).where(JobRecord.id.in_(job_ids)).values(notified=True))


def collect_categories(users: List[User]) -> dict[str, List[str]]:
    categories = []

    for user in users:
        if user.job_category not in categories:
            categories.append(user.job_category)

    return {
        GOZAMBIAJOBS_NAME: [collect_category_key(
            normalized_category=category, source_site=GOZAMBIAJOBS_NAME) for category in categories
            if category is not None
        ],
        JOBWEBZAMBIA_NAME: [collect_category_key(
            normalized_category=category, source_site=JOBWEBZAMBIA_NAME) for category in categories
            if category is not None
        ]
    }


# User CRUD
def add_user(email: str, job_category: str | None = None, target_location: str = "all",
             job_type: str = "all") -> UserRecord:
    user = UserRecord(email=email.strip().lower(), job_category=job_category,
                      target_location=target_location, job_type=job_type)
    with SessionLocal.begin() as session:
        session.add(user)
        session.flush()
        session.expunge(user)
    return user


def delete_user(user_id: int) -> bool:
    with SessionLocal.begin() as session:
        return bool(session.execute(delete(UserRecord).where(UserRecord.id == user_id)).rowcount)


def delete_all_users() -> int:
    with SessionLocal.begin() as session:
        return session.execute(delete(UserRecord)).rowcount or 0


def get_all_users() -> list[UserRecord]:
    with SessionLocal() as session:
        return list(session.scalars(select(UserRecord).order_by(UserRecord.id)).all())


# Job CRUD
def delete_job(job_id: int) -> bool:
    with SessionLocal.begin() as session:
        return bool(session.execute(delete(JobRecord).where(JobRecord.id == job_id)).rowcount)


def delete_all_jobs() -> int:
    with SessionLocal.begin() as session:
        return session.execute(delete(JobRecord)).rowcount or 0


def get_all_jobs() -> list[JobRecord]:
    with SessionLocal() as session:
        return list(session.scalars(select(JobRecord).order_by(JobRecord.id)).all())


# Log CRUD
def delete_log(log_id: int) -> bool:
    with SessionLocal.begin() as session:
        return bool(session.execute(delete(LogRecord).where(LogRecord.id == log_id)).rowcount)


def delete_all_logs() -> int:
    with SessionLocal.begin() as session:
        return session.execute(delete(LogRecord)).rowcount or 0


def get_all_logs() -> list[LogRecord]:
    with SessionLocal() as session:
        return list(session.scalars(select(LogRecord).order_by(LogRecord.timestamp, LogRecord.id)).all())


def save_logs(entries: list[dict]) -> int:
    """Write noteworthy run events with a single batched database operation."""
    if not entries:
        return 0
    with SessionLocal.begin() as session:
        session.add_all([LogRecord(**entry) for entry in entries])
    return len(entries)


if __name__ == "__main__":
    init_db()
    email = ""
    job_category = ""
    target_location = ""
    job_type = ""
    user = add_user(
        email=email, job_category=job_category,
        target_location=target_location, job_type=job_type
    )
    print(user)
