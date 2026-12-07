from dataclasses import dataclass

@dataclass
class User:
    id: int
    email: str
    job_category: str
    target_location: str
    job_type: str


