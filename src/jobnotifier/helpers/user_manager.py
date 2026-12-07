from sqlalchemy import select

from jobnotifier.models.user import User
from jobnotifier.database.entities import UserRecord
from jobnotifier.database.connection import SessionLocal


class UserManager:
    def __init__(self):
        self.users = []
        self.load_users()

    def load_users(self):
        with SessionLocal() as session:
            users = session.scalars(select(UserRecord)).all()

            self.users = [
                User(
                    id=user.id,
                    email=user.email,
                    job_category=user.job_category,
                    target_location=user.target_location,
                    job_type=user.job_type,
                )
                for user in users
            ]

    def get_users(self):
        return self.users

    def refresh_users(self):
        self.load_users()

