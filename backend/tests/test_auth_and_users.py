"""Tests for authentication, JWT protection, and user profiles."""


def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_register_and_login(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "name": "Grace Hopper",
            "email": "grace@example.com",
            "password": "CompilerPassword123!",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert "access_token" in data
    assert data["user"]["email"] == "grace@example.com"

    # Duplicate email should return 409
    dup = client.post(
        "/api/auth/register",
        json={
            "name": "Grace Hopper",
            "email": "grace@example.com",
            "password": "CompilerPassword123!",
        },
    )
    assert dup.status_code == 409

    # Login
    login = client.post(
        "/api/auth/login",
        json={"email": "grace@example.com", "password": "CompilerPassword123!"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_protected_profile_route(client, auth_headers):
    unauth = client.get("/api/users/me")
    assert unauth.status_code == 401

    me = client.get("/api/users/me", headers=auth_headers)
    assert me.status_code == 200
    assert me.json()["name"] == "Ada Lovelace"

    updated = client.put(
        "/api/users/me",
        headers=auth_headers,
        json={
            "languages": ["Python", "JavaScript"],
            "skills": ["FastAPI", "React"],
            "experience_level": "beginner",
            "interests": ["education", "developer-tools"],
        },
    )
    assert updated.status_code == 200
    assert updated.json()["languages"] == ["Python", "JavaScript"]
    assert updated.json()["skills"] == ["FastAPI", "React"]
