from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

from .dependencies import get_gemini_client, get_repository
from .features.career_matcher import CareerMatcherService
from .features.company_hubs import CompanyHubService
from .features.interview_practice import InterviewPracticeService
from .features.local_markets import LocalMarketService
from .integrations.resume_parser import ResumeParser
from .schemas import CareerMatchRequest, InterviewChatRequest, InterviewPracticeRequest

api = Blueprint("api", __name__)


@api.get("/health")
def health():
    return jsonify(
        {"status": "ok", "service": "whatjobs-feature-lab", "version": "0.3.6"}
    )


@api.get("/markets/<path:role>/<location>")
def local_market(role: str, location: str):
    result = LocalMarketService(get_repository()).get_market(role.replace("-", " "), location)
    return jsonify(result)


@api.get("/companies/<slug>")
def company_hub(slug: str):
    return jsonify(CompanyHubService(get_repository()).get_company(slug))


@api.post("/career-matches")
def career_matches():
    resume_metadata = None
    if request.mimetype == "multipart/form-data":
        uploaded_resume = request.files.get("resume")
        resume_text = request.form.get("cv_text") or None
        if uploaded_resume and uploaded_resume.filename:
            settings = current_app.config["SETTINGS"]
            resume_text, resume_metadata = ResumeParser(settings.max_resume_bytes).extract(
                uploaded_resume
            )
        payload_data = {
            "current_role": request.form.get("current_role"),
            "years_experience": request.form.get("years_experience"),
            "preferred_location": request.form.get("preferred_location"),
            "skills": [
                skill.strip()
                for skill in request.form.get("skills", "").split(",")
                if skill.strip()
            ],
            "cv_text": resume_text,
        }
    else:
        payload_data = request.get_json(silent=False)

    payload = CareerMatchRequest.model_validate(payload_data)
    result = CareerMatcherService(get_repository(), get_gemini_client()).match(payload)
    if resume_metadata:
        result["resume"] = resume_metadata
    return jsonify(result)


@api.post("/interview-practice")
def interview_practice():
    payload = InterviewPracticeRequest.model_validate(request.get_json(silent=False))
    result = InterviewPracticeService(get_repository(), get_gemini_client()).generate(payload)
    return jsonify(result)


@api.post("/interview-chat")
def interview_chat():
    payload = InterviewChatRequest.model_validate(request.get_json(silent=False))
    result = InterviewPracticeService(get_repository(), get_gemini_client()).chat(payload)
    return jsonify(result)

