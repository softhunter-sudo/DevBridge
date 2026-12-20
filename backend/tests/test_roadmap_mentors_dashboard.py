"""Tests for Learning Roadmap, Mentor Connect, and Personal Dashboard."""


def test_roadmap_lessons_and_progress(client, auth_headers):
    lessons = client.get("/api/roadmap/lessons")
    assert lessons.status_code == 200
    assert len(lessons.json()["lessons"]) == 10

    prog = client.post(
        "/api/roadmap/progress",
        json={"lesson_id": "lesson-1", "completed": True},
        headers=auth_headers,
    )
    assert prog.status_code == 200
    assert prog.json()["completed_count"] == 1
    assert prog.json()["percentage"] == 10


def test_mentor_profile_and_request_flow(client, auth_headers):
    # Create second user to be a mentor
    mentor_reg = client.post(
        "/api/auth/register",
        json={
            "name": "Linus Torvalds",
            "email": "linus@example.com",
            "password": "KernelPassword123!",
        },
    )
    mentor_token = mentor_reg.json()["access_token"]
    mentor_id = mentor_reg.json()["user"]["id"]
    mentor_headers = {"Authorization": f"Bearer {mentor_token}"}

    profile = client.post(
        "/api/mentors/profile",
        headers=mentor_headers,
        json={
            "headline": "Open Source Maintainer & Systems Mentor",
            "bio": "Happy to help beginners make their first PRs.",
            "skills": ["Git", "C", "Python"],
            "expertise_areas": ["Code Review", "Testing"],
            "languages": ["Python", "C"],
            "is_available": True,
        },
    )
    assert profile.status_code == 200

    directory = client.get("/api/mentors")
    assert directory.status_code == 200
    assert len(directory.json()["items"]) == 1

    req = client.post(
        "/api/mentors/requests",
        headers=auth_headers,
        json={
            "mentor_user_id": mentor_id,
            "goal": "Make my first Python open-source PR",
            "message": "Hi! I would love guidance on choosing my first issue.",
        },
    )
    assert req.status_code == 201
    req_id = req.json()["id"]
    assert req.json()["status"] == "pending"

    accept = client.patch(
        f"/api/mentors/requests/{req_id}",
        headers=mentor_headers,
        json={"status": "accepted"},
    )
    assert accept.status_code == 200
    assert accept.json()["status"] == "accepted"


def test_dashboard_summary(client, auth_headers):
    resp = client.get("/api/dashboard", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["user"]["name"] == "Ada Lovelace"
    assert data["stats"]["total_lessons_count"] == 10
