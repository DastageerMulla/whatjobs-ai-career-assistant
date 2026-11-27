from __future__ import annotations

import io


def test_health(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_local_market(client):
    response = client.get("/api/v1/markets/software-engineer/London")
    assert response.status_code == 200
    body = response.get_json()
    assert body["role"] == "Software Engineer"
    assert body["salary"]["average"] == 62000
    assert body["job_count"] == 5
    assert len(body["top_companies"]) == 5
    assert all(job["company_name"] for job in body["jobs"])
    assert body["data_source"] == "local_sample_data"


def test_company_hub(client):
    response = client.get("/api/v1/companies/northstar-digital")
    assert response.status_code == 200
    body = response.get_json()
    assert body["company"]["verified"] is True
    assert len(body["jobs"]) >= 1


def test_missing_company(client):
    response = client.get("/api/v1/companies/not-real")
    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "company_not_found"


def test_career_validation(client):
    response = client.post("/api/v1/career-matches", json={"skills": []})
    assert response.status_code == 422


def test_ai_requires_api_key(client):
    response = client.post(
        "/api/v1/interview-practice",
        json={"role": "Software Engineer", "experience_level": "mid", "skills": ["Python"]},
    )
    assert response.status_code == 503
    assert response.get_json()["error"]["code"] == "ai_not_configured"


def test_career_matcher_accepts_text_resume_upload(client):
    response = client.post(
        "/api/v1/career-matches",
        data={
            "current_role": "Support Executive",
            "years_experience": "3",
            "preferred_location": "London",
            "skills": "CRM, communication",
            "resume": (io.BytesIO(b"Three years of customer support experience."), "resume.txt"),
        },
        content_type="multipart/form-data",
    )
    assert response.status_code == 503
    assert response.get_json()["error"]["code"] == "ai_not_configured"


def test_pages_render(client):
    for path in ["/", "/local-market", "/company-hubs", "/career-matcher", "/interview-practice"]:
        assert client.get(path).status_code == 200

