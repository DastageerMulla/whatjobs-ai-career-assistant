from __future__ import annotations

from whatjobs_features.features.career_matcher import CareerMatcherService
from whatjobs_features.features.interview_practice import InterviewPracticeService
from whatjobs_features.schemas import (
    CareerAIResponse,
    CareerMatchRequest,
    InterviewAIResponse,
    InterviewChatAIResponse,
    InterviewChatRequest,
    InterviewPracticeRequest,
)


class FakeGemini:
    model = "fake-model"

    def generate_structured(self, _prompt, schema):
        if schema is CareerAIResponse:
            return schema.model_validate(
                {
                    "matches": [
                        {
                            "role": "Software Engineer",
                            "match_score": 88,
                            "suitability_reason": "Strong transferable technical skills.",
                            "transferable_skills": ["Python"],
                            "missing_skills": ["Flask"],
                        }
                    ]
                }
            )
        if schema is InterviewAIResponse:
            return schema.model_validate(
                {
                    "questions": [
                        {
                            "question": f"Question {index}",
                            "category": "technical",
                            "difficulty": "medium",
                            "answer_guidance": ["Use an example"],
                            "sample_answer": "I used Python to solve a relevant technical problem.",
                            "skills_assessed": ["Python"],
                        }
                        for index in range(1, 6)
                    ]
                }
            )
        if schema is InterviewChatAIResponse:
            return schema.model_validate(
                {
                    "answer": "Use the STAR method and quantify the result.",
                    "suggested_follow_ups": ["Can you review my example?"],
                }
            )
        raise AssertionError("Unexpected schema")


def test_career_matcher_enriches_ai_response(app):
    from whatjobs_features.repositories import JsonRepository

    with app.app_context():
        repository = JsonRepository(app.config["SETTINGS"].data_dir)
        service = CareerMatcherService(repository, FakeGemini())
        request = CareerMatchRequest(
            current_role="Support",
            years_experience=3,
            skills=["Python"],
            preferred_location="London",
        )
        result = service.match(request)
        assert result["matches"][0]["salary"]["average"] == 62000
        assert result["matches"][0]["jobs"]


def test_interview_service_returns_five_questions(app):
    from whatjobs_features.repositories import JsonRepository

    with app.app_context():
        repository = JsonRepository(app.config["SETTINGS"].data_dir)
        service = InterviewPracticeService(repository, FakeGemini())
        request = InterviewPracticeRequest(
            role="Software Engineer",
            experience_level="mid",
            skills=["Python"],
        )
        result = service.generate(request)
        assert len(result["questions"]) == 5


def test_interview_chat_uses_user_context(app):
    from whatjobs_features.repositories import JsonRepository

    with app.app_context():
        repository = JsonRepository(app.config["SETTINGS"].data_dir)
        service = InterviewPracticeService(repository, FakeGemini())
        request = InterviewChatRequest(
            role="Software Engineer",
            experience_level="mid",
            skills=["Python", "Flask"],
            question="How should I answer a problem-solving question?",
        )
        result = service.chat(request)
        assert "STAR" in result["answer"]
        assert result["model"] == "fake-model"

