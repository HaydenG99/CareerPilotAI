"""End-to-end API tests using FastAPI's TestClient."""

from __future__ import annotations


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def _create_resume(client, payload) -> int:
    resp = client.post("/api/v1/resumes", json=payload)
    assert resp.status_code == 201, resp.text
    return resp.json()["id"]


def test_resume_crud_flow(client, example_resume_payload):
    resume_id = _create_resume(client, example_resume_payload)

    resp = client.get(f"/api/v1/resumes/{resume_id}")
    assert resp.status_code == 200
    assert resp.json()["full_name"] == "Jordan Rivera"

    resp = client.get("/api/v1/resumes")
    assert len(resp.json()) == 1

    resp = client.delete(f"/api/v1/resumes/{resume_id}")
    assert resp.status_code == 204
    assert client.get(f"/api/v1/resumes/{resume_id}").status_code == 404


def test_tailor_endpoint(client, example_resume_payload, sample_job):
    resume_id = _create_resume(client, example_resume_payload)
    resp = client.post(
        f"/api/v1/resumes/{resume_id}/tailor",
        json={"job_description": sample_job},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["ats_score"]["total"] > 0
    assert body["selected_experiences"]


def test_job_parse_and_score(client, example_resume_payload, sample_job):
    resume_id = _create_resume(client, example_resume_payload)

    resp = client.post("/api/v1/jobs/parse", json={"job_description": sample_job})
    assert resp.status_code == 200
    assert "python" in resp.json()["keywords"]

    resp = client.post(
        "/api/v1/jobs/score",
        json={"resume_id": resume_id, "job_description": sample_job},
    )
    assert resp.status_code == 200
    assert 0 <= resp.json()["total"] <= 100


def test_cover_letter_stub(client, example_resume_payload, sample_job):
    resume_id = _create_resume(client, example_resume_payload)
    resp = client.post(
        "/api/v1/cover-letters",
        json={
            "resume_id": resume_id,
            "job_description": sample_job,
            "company": "DataForge",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["provider"] == "stub"
    assert body["content"]


def test_application_tracker_flow(client):
    resp = client.post(
        "/api/v1/applications",
        json={"company": "DataForge", "title": "Backend Engineer"},
    )
    assert resp.status_code == 201
    app_id = resp.json()["id"]

    resp = client.patch(
        f"/api/v1/applications/{app_id}", json={"status": "applied"}
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "applied"

    resp = client.get("/api/v1/applications")
    assert len(resp.json()) == 1

    assert client.delete(f"/api/v1/applications/{app_id}").status_code == 204
