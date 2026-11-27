from __future__ import annotations

from collections import Counter

from ..errors import AppError
from ..repositories import JsonRepository


class CompanyHubService:
    def __init__(self, repository: JsonRepository):
        self.repository = repository

    def get_company(self, slug: str) -> dict:
        company = next(
            (item for item in self.repository.companies() if item.slug == slug.casefold()), None
        )
        if not company:
            raise AppError("Company not found", 404, "company_not_found")
        jobs = [job for job in self.repository.jobs() if job.company_id == company.id]
        roles = Counter(job.title for job in jobs)
        locations = Counter(job.location for job in jobs)
        return {
            "company": company.model_dump(),
            "jobs": [job.model_dump() for job in jobs],
            "available_roles": dict(roles),
            "available_locations": dict(locations),
            "data_source": "local_sample_data",
        }

