from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Job(BaseModel):
    id: str
    title: str
    company_id: str
    location: str
    salary_min: int
    salary_max: int
    currency: str = "GBP"
    employment_type: str
    skills: list[str]
    apply_url: str
    posted_days_ago: int


class Company(BaseModel):
    id: str
    slug: str
    name: str
    verified: bool
    logo: str
    industry: str
    headquarters: str
    description: str


class SalaryRecord(BaseModel):
    role: str
    location: str
    minimum: int
    average: int
    maximum: int
    currency: str = "GBP"


class MarketRecord(BaseModel):
    role: str
    location: str
    demand: Literal["low", "medium", "high"]
    related_roles: list[str]


class InterviewQuestion(BaseModel):
    id: str
    role: str
    category: str
    difficulty: Literal["easy", "medium", "hard"]
    question: str
    guidance: list[str]


class CareerMatchRequest(BaseModel):
    current_role: str = Field(min_length=2, max_length=120)
    years_experience: int = Field(ge=0, le=60)
    skills: list[str] = Field(min_length=1, max_length=30)
    preferred_location: str = Field(min_length=2, max_length=120)
    cv_text: str | None = Field(default=None, max_length=50_000)

    @field_validator("skills")
    @classmethod
    def normalize_skills(cls, skills: list[str]) -> list[str]:
        cleaned = list(dict.fromkeys(skill.strip() for skill in skills if skill.strip()))
        if not cleaned:
            raise ValueError("At least one non-empty skill is required")
        return cleaned


class CareerSuggestion(BaseModel):
    role: str
    match_score: int = Field(ge=0, le=100)
    suitability_reason: str
    transferable_skills: list[str]
    missing_skills: list[str]


class CareerAIResponse(BaseModel):
    matches: list[CareerSuggestion] = Field(min_length=1, max_length=5)


class InterviewPracticeRequest(BaseModel):
    role: str = Field(min_length=2, max_length=120)
    experience_level: Literal["entry", "mid", "senior"]
    skills: list[str] = Field(default_factory=list, max_length=30)
    job_description: str | None = Field(default=None, max_length=15_000)
    cv_text: str | None = Field(default=None, max_length=50_000)


class GeneratedQuestion(BaseModel):
    question: str
    category: str
    difficulty: Literal["easy", "medium", "hard"]
    answer_guidance: list[str]
    sample_answer: str
    skills_assessed: list[str]


class InterviewAIResponse(BaseModel):
    questions: list[GeneratedQuestion] = Field(min_length=3, max_length=8)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4_000)


class InterviewChatRequest(BaseModel):
    role: str = Field(min_length=2, max_length=120)
    experience_level: Literal["entry", "mid", "senior"]
    skills: list[str] = Field(default_factory=list, max_length=30)
    job_description: str | None = Field(default=None, max_length=15_000)
    question: str = Field(min_length=2, max_length=4_000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=12)


class InterviewChatAIResponse(BaseModel):
    answer: str = Field(min_length=1, max_length=8_000)
    suggested_follow_ups: list[str] = Field(default_factory=list, max_length=3)

