def test_profile_defaults_and_update(client, auth_headers):
    response = client.get("/api/v1/profile", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["daily_goal_minutes"] == 10

    updated = client.put("/api/v1/profile", headers=auth_headers, json={
        "daily_goal_minutes": 20,
        "preferred_session_seconds": 90,
        "onboarding_completed": True,
    })
    assert updated.status_code == 200
    assert updated.json()["daily_goal_minutes"] == 20
    assert updated.json()["preferred_session_seconds"] == 90
    assert updated.json()["onboarding_completed"] is True


def test_profile_rejects_invalid_goal(client, auth_headers):
    response = client.put("/api/v1/profile", headers=auth_headers, json={
        "daily_goal_minutes": 2,
        "preferred_session_seconds": 90,
        "onboarding_completed": True,
    })
    assert response.status_code == 422


def test_progress_dashboard_and_daily_challenge(client, auth_headers):
    progress = client.get("/api/v1/progress", headers=auth_headers)
    assert progress.status_code == 200
    data = progress.json()
    assert data["total_attempts"] == 0
    assert data["personal_best_score"] == 0
    assert data["personal_best_accuracy"] == 0.0
    assert len(data["weekly_activity"]) == 7
    assert "recommendation" in data
    assert "achievements" in data

    challenge = client.get("/api/v1/daily-challenge")
    assert challenge.status_code == 200
    assert challenge.json()["technique_id"]


def test_lesson_completion_is_idempotent(client, auth_headers):
    technique_id = "addition.make_next_ten"
    first = client.post(f"/api/v1/curriculum/techniques/{technique_id}/complete", headers=auth_headers)
    second = client.post(f"/api/v1/curriculum/techniques/{technique_id}/complete", headers=auth_headers)
    assert first.status_code == 200
    assert second.status_code == 200
    progress = client.get("/api/v1/progress", headers=auth_headers).json()
    assert progress["completed_lessons"] == 1


def test_progress_aggregates_recorded_attempts(client, auth_headers, engine):
    from uuid import UUID

    from sqlmodel import Session

    from app.db_models import ProblemModel

    created = client.post(
        "/api/v1/sessions",
        headers=auth_headers,
        json={"duration": 60, "techniques": ["addition.make_next_ten"]},
    )
    assert created.status_code == 200
    session_id = created.json()["id"]
    problem = client.get(
        f"/api/v1/sessions/{session_id}/next_problem", headers=auth_headers
    ).json()
    with Session(engine) as db:
        stored = db.get(ProblemModel, UUID(problem["id"]))
        correct_answer = stored.answer

    submitted = client.post(
        "/api/v1/sessions/answer",
        headers=auth_headers,
        json={"session_id": session_id, "answer": correct_answer},
    )
    assert submitted.status_code == 200

    data = client.get("/api/v1/progress", headers=auth_headers).json()
    assert data["total_sessions"] == 1
    assert data["total_attempts"] == 1
    assert data["overall_accuracy"] == 100.0
    assert data["personal_best_score"] == 1
    assert data["personal_best_accuracy"] == 100.0
    assert data["technique_mastery"][0]["technique_id"] == "addition.make_next_ten"
    assert data["recommendation"]["technique_id"] == "addition.make_next_ten"
