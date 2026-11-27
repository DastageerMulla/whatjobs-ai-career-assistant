from __future__ import annotations

import json
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, TypeAdapter

from .schemas import Company, InterviewQuestion, Job, MarketRecord, SalaryRecord

ModelT = TypeVar("ModelT", bound=BaseModel)


class JsonRepository:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir

    def _load(self, filename: str, model: type[ModelT]) -> list[ModelT]:
        path = self.data_dir / filename
        with path.open(encoding="utf-8") as file:
            return TypeAdapter(list[model]).validate_python(json.load(file))

    def jobs(self) -> list[Job]:
        return self._load("jobs.json", Job)

    def companies(self) -> list[Company]:
        return self._load("companies.json", Company)

    def salaries(self) -> list[SalaryRecord]:
        return self._load("salaries.json", SalaryRecord)

    def markets(self) -> list[MarketRecord]:
        return self._load("market_statistics.json", MarketRecord)

    def interview_questions(self) -> list[InterviewQuestion]:
        return self._load("interview_questions.json", InterviewQuestion)

    def find_jobs(self, role: str, location: str | None = None, limit: int = 10) -> list[Job]:
        jobs = self.jobs()
        exact_matches = [
            job
            for job in jobs
            if job.title.casefold() == role.casefold()
            and (location is None or job.location.casefold() == location.casefold())
        ]
        if exact_matches:
            return exact_matches[:limit]

        role_terms = set(role.casefold().split())

        def matches(job: Job) -> bool:
            title_terms = set(job.title.casefold().split())
            role_match = bool(role_terms & title_terms)
            location_match = location is None or job.location.casefold() == location.casefold()
            return role_match and location_match

        return [job for job in jobs if matches(job)][:limit]

    def enrich_jobs(self, jobs: list[Job]) -> list[dict]:
        company_names = {company.id: company.name for company in self.companies()}
        return [
            {
                **job.model_dump(),
                "company_name": company_names.get(job.company_id, "Unknown company"),
            }
            for job in jobs
        ]

