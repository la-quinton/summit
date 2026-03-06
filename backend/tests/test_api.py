"""
Integration tests for all API endpoints.
These use the TestClient which exercises the full request/response cycle
including dependency injection, serialisation, and HTTP status codes.
"""


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "OK"}


class TestAuthEndpoints:
    def test_register_returns_201_with_token(self, client):
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "new@example.com",
                "password": "password123",
            },
        )
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_register_duplicate_email_returns_400(self, client):
        payload = {"email": "dup@example.com", "password": "password123"}
        client.post("/api/v1/auth/register", json=payload)
        response = client.post("/api/v1/auth/register", json=payload)
        assert response.status_code == 400

    def test_login_returns_token(self, client):
        client.post(
            "/api/v1/auth/register", json={"email": "login@example.com", "password": "pass123"}
        )
        response = client.post(
            "/api/v1/auth/login", json={"email": "login@example.com", "password": "pass123"}
        )
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_login_wrong_password_returns_401(self, client):
        client.post(
            "/api/v1/auth/register", json={"email": "wp@example.com", "password": "correct"}
        )
        response = client.post(
            "/api/v1/auth/login", json={"email": "wp@example.com", "password": "wrong"}
        )
        assert response.status_code == 401

    def test_invalid_email_format_returns_422(self, client):
        response = client.post(
            "/api/v1/auth/register", json={"email": "not-an-email", "password": "pass123"}
        )
        assert response.status_code == 422


class TestTechniquesEndpoint:
    def test_returns_list_of_techniques(self, client):
        response = client.get("/api/v1/techniques")
        assert response.status_code == 200
        assert "techniques" in response.json()

    def test_returns_twelve_techniques(self, client):
        response = client.get("/api/v1/techniques")
        assert len(response.json()["techniques"]) == 12


class TestSessionEndpoints:
    def test_create_session_as_guest(self, client):
        response = client.post(
            "/api/v1/sessions",
            json={
                "duration": 60,
                "techniques": ["2-digit Addition"],
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["duration"] == 60

    def test_create_session_as_authenticated_user(self, client, auth_headers):
        response = client.post(
            "/api/v1/sessions",
            json={
                "duration": 120,
                "techniques": ["2-digit Addition", "2-digit Subtraction"],
            },
            headers=auth_headers,
        )
        assert response.status_code == 200

    def test_create_session_unknown_technique_returns_422(self, client):
        response = client.post(
            "/api/v1/sessions",
            json={
                "duration": 60,
                "techniques": ["Fake Technique"],
            },
        )
        assert response.status_code == 422

    def test_create_session_empty_techniques_returns_422(self, client):
        response = client.post(
            "/api/v1/sessions",
            json={
                "duration": 60,
                "techniques": [],
            },
        )
        assert response.status_code == 422

    def test_get_next_problem(self, client):
        session = client.post(
            "/api/v1/sessions",
            json={
                "duration": 60,
                "techniques": ["2-digit Addition"],
            },
        ).json()

        response = client.get(f"/api/v1/sessions/{session['id']}/next_problem")
        assert response.status_code == 200
        data = response.json()
        assert "question" in data
        assert "answer" in data

    def test_submit_answer(self, client):
        session = client.post(
            "/api/v1/sessions",
            json={
                "duration": 60,
                "techniques": ["2-digit Addition"],
            },
        ).json()

        problem = client.get(f"/api/v1/sessions/{session['id']}/next_problem").json()

        response = client.post(
            "/api/v1/sessions/answer",
            json={
                "session_id": session["id"],
                "answer": problem["answer"],
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["correct"] is True
        assert data["current_score"] == 1

    def test_get_session_requires_auth(self, client):
        session = client.post(
            "/api/v1/sessions",
            json={
                "duration": 60,
                "techniques": ["2-digit Addition"],
            },
        ).json()
        response = client.get(f"/api/v1/sessions/{session['id']}")
        assert response.status_code == 401

    def test_get_session_returns_problems(self, client, auth_headers):
        session = client.post(
            "/api/v1/sessions",
            json={
                "duration": 60,
                "techniques": ["2-digit Addition"],
            },
            headers=auth_headers,
        ).json()

        problem = client.get(
            f"/api/v1/sessions/{session['id']}/next_problem",
            headers=auth_headers,
        ).json()

        client.post(
            "/api/v1/sessions/answer",
            json={
                "session_id": session["id"],
                "answer": problem["answer"],
            },
            headers=auth_headers,
        )

        response = client.get(f"/api/v1/sessions/{session['id']}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data["problems"]) == 1


class TestStatsEndpoint:
    def test_stats_requires_auth(self, client):
        response = client.get("/api/v1/stats")
        assert response.status_code == 401

    def test_stats_returns_zero_for_new_user(self, client, auth_headers):
        response = client.get("/api/v1/stats", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total_sessions"] == 0
        assert data["total_problems"] == 0

    def test_stats_after_session(self, client, auth_headers):
        session = client.post(
            "/api/v1/sessions",
            json={
                "duration": 60,
                "techniques": ["2-digit Addition"],
            },
            headers=auth_headers,
        ).json()

        problem = client.get(
            f"/api/v1/sessions/{session['id']}/next_problem",
            headers=auth_headers,
        ).json()

        client.post(
            "/api/v1/sessions/answer",
            json={
                "session_id": session["id"],
                "answer": problem["answer"],
            },
            headers=auth_headers,
        )

        response = client.get("/api/v1/stats", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total_sessions"] == 1
        assert data["total_problems"] == 1
        assert data["overall_accuracy"] == 100.0
