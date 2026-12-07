from datetime import date, datetime, timedelta

from jobnotifier.models.job import Job
from jobnotifier.models.user import User
from jobnotifier.config.settings import Settings


def filter_by_date(jobs: list[Job]) -> list[Job]:
    """
    Function that takes in a list of jobs and returns
    a list of filtered jobs by date.

    :param jobs: list of scraped jobs
    :return: list of jobs filtered by date
    """
    TARGET_PAST_DAYS = Settings.TARGET_PAST_DAYS

    if TARGET_PAST_DAYS:
        today = date.today()
        start_date = today - timedelta(days=TARGET_PAST_DAYS)

        filtered_jobs = [
            job for job in jobs
            if datetime.strptime(job.posted_date, "%Y-%m-%d").date() >= start_date
        ]

        return filtered_jobs

    else:
        return jobs


def filter_by_location(jobs: list[Job], users: list[User]) -> list[Job]:
    """
    Function that takes in a list of jobs and returns
    a list of filtered jobs by location.

    :param users: list of users
    :param jobs: list of scraped jobs
    :return: list of jobs filtered by location
    """

    TARGET_LOCATIONS = []

    for user in users:
        if user.target_location:
            TARGET_LOCATIONS.append(user.target_location.lower())

    if "all" in TARGET_LOCATIONS:
        return jobs

    else:
        filtered_jobs = [
            job for job in jobs
            if any(location in job.location.lower() for location in TARGET_LOCATIONS)
        ]

        return filtered_jobs


def filter_by_jobtype(jobs: list[Job], users: list[User]) -> list[Job]:
    """
    Function that takes in a list of jobs and returns
    a list of filtered jobs by job type.

    :param users: list of users
    :param jobs: list of scraped jobs
    :return: list of jobs filtered by job type
    """

    TARGET_JOBTYPES = []

    for user in users:
        if user.job_type:
            TARGET_JOBTYPES.append(user.job_type.lower())

    if "all" in TARGET_JOBTYPES:
        return jobs

    else:
        filtered_jobs = [
            job for job in jobs
            if any(job_type in job.type.lower() for job_type in TARGET_JOBTYPES)
        ]

        return filtered_jobs

