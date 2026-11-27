from __future__ import annotations

from ..errors import AppError
from ..repositories import JsonRepository


class LocalMarketService:
    def __init__(self, repository: JsonRepository):
        self.repository = repository

    def get_market(self, role: str, location: str) -> dict:
        market = next(
            (
                item
                for item in self.repository.markets()
                if item.role.casefold() == role.casefold()
                and item.location.casefold() == location.casefold()
            ),
            None,
        )
        if not market:
            raise AppError(
                "No market data found for that role and location",
                404,
                "market_not_found",
            )
        salary = next(
            (
                item
                for item in self.repository.salaries()
                if item.role.casefold() == role.casefold()
                and item.location.casefold() == location.casefold()
            ),
            None,
        )
        jobs = self.repository.find_jobs(role, location, 20)
        company_by_id = {company.id: company for company in self.repository.companies()}
        companies = []
        seen = set()
        for job in jobs:
            if job.company_id not in seen and job.company_id in company_by_id:
                companies.append(company_by_id[job.company_id])
                seen.add(job.company_id)
        return {
            "role": market.role,
            "location": market.location,
            "demand": market.demand,
            "related_roles": market.related_roles,
            "salary": salary.model_dump() if salary else None,
            "job_count": len(jobs),
            "jobs": self.repository.enrich_jobs(jobs),
            "top_companies": [company.model_dump() for company in companies[:5]],
            "data_source": "local_sample_data",
        }

