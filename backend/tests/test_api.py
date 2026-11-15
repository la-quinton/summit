"""Integration tests for public API behaviour and ownership boundaries."""
from uuid import UUID

from sqlmodel import Session
from app.db_models import ProblemModel


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        assert client.get("/health").json() == {"status": "OK"}


class TestAuthEndpoints:
    def test_register_returns_token(self, client):
        response = client.post("/api/v1/auth/register", json={"email": "new@example.com", "password": "password123"})
        assert response.status_code == 201
        assert response.json()["access_token"]

    def test_register_duplicate_email_case_insensitive(self, client):
        payload = {"email": "Dup@example.com", "password": "password123"}
        client.post("/api/v1/auth/register", json=payload)
        response = client.post("/api/v1/auth/register", json={**payload, "email": "dup@example.com"})
        assert response.status_code == 400

    def test_weak_password_rejected(self, client):
        assert client.post("/api/v1/auth/register", json={"email": "weak@example.com", "password": "short"}).status_code == 422

    def test_invalid_email_format_returns_422(self, client):
        assert client.post("/api/v1/auth/register", json={"email": "not-an-email", "password": "password123"}).status_code == 422

    def test_login_returns_token(self, client):
        client.post("/api/v1/auth/register", json={"email": "login@example.com", "password": "password123"})
        response = client.post("/api/v1/auth/login", json={"email": "login@example.com", "password": "password123"})
        assert response.status_code == 200
        assert response.json()["access_token"]

    def test_account_deletion_removes_account(self, client, auth_headers):
        assert client.delete("/api/v1/auth/me", headers=auth_headers).status_code == 204
        assert client.get("/api/v1/stats", headers=auth_headers).status_code == 401


class TestTechniquesAndCurriculum:
    def test_legacy_techniques_endpoint_preserves_existing_registry(self, client):
        data = client.get("/api/v1/techniques").json()
        assert len(data["techniques"]) == 12

    def test_curriculum_has_topics_and_strategy_lessons(self, client):
        data = client.get("/api/v1/curriculum").json()
        assert data["topics"]
        assert data["techniques"]
        assert all(item["lesson"] and item["worked_examples"] for item in data["techniques"])

    def test_curriculum_technique_detail(self, client):
        response = client.get("/api/v1/curriculum/techniques/addition.make_next_ten")
        assert response.status_code == 200
        assert response.json()["title"] == "Make the next ten"


class TestSessionEndpoints:
    def test_create_guest_session_and_answer_is_not_exposed(self, client):
        created = client.post("/api/v1/sessions", json={"duration": 60, "techniques": ["addition.make_next_ten"]})
        assert created.status_code == 200
        session = created.json()
        problem = client.get(f"/api/v1/sessions/{session['id']}/next_problem").json()
        assert "answer" not in problem or problem["answer"] is None
        assert problem["question"]

    def test_guest_can_read_own_session_but_not_another_users(self, client, auth_headers):
        guest = client.post("/api/v1/sessions", json={"duration": 60, "techniques": ["2-digit Addition"]}).json()
        assert client.get(f"/api/v1/sessions/{guest['id']}").status_code == 200
        assert client.get(f"/api/v1/sessions/{guest['id']}", headers=auth_headers).status_code == 404

    def test_authenticated_session_is_private(self, client, auth_headers):
        session = client.post("/api/v1/sessions", json={"duration": 60, "techniques": ["2-digit Addition"]}, headers=auth_headers).json()
        assert client.get(f"/api/v1/sessions/{session['id']}", headers=auth_headers).status_code == 200
        assert client.get(f"/api/v1/sessions/{session['id']}").status_code == 404

    def test_invalid_optional_token_is_not_treated_as_guest(self, client):
        response = client.post("/api/v1/sessions", json={"duration": 60, "techniques": ["2-digit Addition"]}, headers={"Authorization": "Bearer invalid"})
        assert response.status_code == 401

    def test_invalid_duration_rejected(self, client):
        assert client.post("/api/v1/sessions", json={"duration": 301, "techniques": ["2-digit Addition"]}).status_code == 422

    def test_answer_submission_returns_feedback(self, client, engine):
        session = client.post("/api/v1/sessions", json={"duration": 60, "techniques": ["addition.make_next_ten"]}).json()
        problem = client.get(f"/api/v1/sessions/{session['id']}/next_problem").json()
        with Session(engine) as db:
            stored = db.get(ProblemModel, UUID(problem["id"]))
            answer = stored.answer
        response = client.post("/api/v1/sessions/answer", json={"session_id": session["id"], "answer": answer})
        assert response.status_code == 200
        data = response.json()
        assert data["correct"] is True
        assert data["correct_answer"] == answer
        assert data["solution_steps"]

    def test_guest_results_reveal_answer_only_after_submission(self, client, engine):
        session = client.post("/api/v1/sessions", json={"duration": 60, "techniques": ["2-digit Addition"]}).json()
        problem = client.get(f"/api/v1/sessions/{session['id']}/next_problem").json()
        pending = client.get(f"/api/v1/sessions/{session['id']}").json()["problems"][0]
        assert pending["answer"] is None
        with Session(engine) as db:
            stored = db.get(ProblemModel, UUID(problem["id"]))
            answer = stored.answer
        client.post("/api/v1/sessions/answer", json={"session_id": session["id"], "answer": answer})
        result = client.get(f"/api/v1/sessions/{session['id']}").json()
        assert result["problems"][0]["answer"] == answer


class TestStatsEndpoint:
    def test_stats_requires_auth(self, client):
        assert client.get("/api/v1/stats").status_code == 401

    def test_stats_returns_zero_for_new_user(self, client, auth_headers):
        data = client.get("/api/v1/stats", headers=auth_headers).json()
        assert data["total_sessions"] == 0
        assert data["total_problems"] == 0

    def test_stats_attribute_attempt_to_the_actual_strategy(self, client, auth_headers, engine):
        session = client.post(
            "/api/v1/sessions",
            json={"duration": 60, "techniques": ["addition.make_next_ten"]},
            headers=auth_headers,
        ).json()
        problem = client.get(
            f"/api/v1/sessions/{session['id']}/next_problem", headers=auth_headers
        ).json()
        with Session(engine) as db:
            stored = db.get(ProblemModel, UUID(problem["id"]))
            answer = stored.answer
        client.post(
            "/api/v1/sessions/answer",
            json={"session_id": session["id"], "answer": answer},
            headers=auth_headers,
        )
        stats = client.get("/api/v1/stats", headers=auth_headers).json()
        assert stats["total_sessions"] == 1
        assert stats["total_problems"] == 1
        assert stats["overall_accuracy"] == 100.0
        assert stats["technique_breakdown"][0]["technique"] == "Make the next ten"
