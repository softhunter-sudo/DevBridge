"""Tests for mocked GitHub API integration, saved repos, bookmarks, and matching."""

import respx
from httpx import Response

from app.services.matching_service import rank_repositories_for_user


@respx.mock
def test_search_repositories_mocked(client):
    respx.get("https://api.github.com/search/repositories").mock(
        return_value=Response(
            200,
            json={
                "total_count": 1,
                "items": [
                    {
                        "id": 101,
                        "name": "devbridge-sample",
                        "full_name": "octocat/devbridge-sample",
                        "description": "A Python FastAPI starter for open source",
                        "owner": {"login": "octocat", "avatar_url": "https://example.com/a.png"},
                        "language": "Python",
                        "stargazers_count": 420,
                        "forks_count": 55,
                        "open_issues_count": 12,
                        "topics": ["fastapi", "education"],
                        "html_url": "https://github.com/octocat/devbridge-sample",
                        "updated_at": "2026-12-01T00:00:00Z",
                        "pushed_at": "2026-12-10T00:00:00Z",
                    }
                ],
            },
        )
    )

    resp = client.get("/api/projects/search?query=fastapi&language=Python")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_count"] == 1
    assert data["items"][0]["full_name"] == "octocat/devbridge-sample"


@respx.mock
def test_search_beginner_issues_mocked(client):
    respx.get("https://api.github.com/search/issues").mock(
        return_value=Response(
            200,
            json={
                "total_count": 1,
                "items": [
                    {
                        "id": 9001,
                        "number": 42,
                        "title": "Add unit tests for auth route",
                        "repository_url": "https://api.github.com/repos/octocat/devbridge-sample",
                        "labels": [{"name": "good first issue", "color": "7057ff"}],
                        "body": "We need unit tests for login.",
                        "state": "open",
                        "created_at": "2026-12-05T10:00:00Z",
                        "html_url": "https://github.com/octocat/devbridge-sample/issues/42",
                        "comments": 2,
                    }
                ],
            },
        )
    )

    resp = client.get("/api/issues/search?language=Python")
    assert resp.status_code == 200
    data = resp.json()
    assert data["items"][0]["repository"] == "octocat/devbridge-sample"
    assert data["items"][0]["labels"][0]["name"] == "good first issue"


def test_save_and_delete_repository(client, auth_headers):
    payload = {
        "repo_id": 101,
        "name": "devbridge-sample",
        "full_name": "octocat/devbridge-sample",
        "description": "Sample",
        "owner": "octocat",
        "language": "Python",
        "stars": 420,
        "forks": 55,
        "html_url": "https://github.com/octocat/devbridge-sample",
    }
    create = client.post("/api/projects/saved", json=payload, headers=auth_headers)
    assert create.status_code == 201

    dup = client.post("/api/projects/saved", json=payload, headers=auth_headers)
    assert dup.status_code == 409

    listing = client.get("/api/projects/saved", headers=auth_headers)
    assert len(listing.json()["items"]) == 1

    delete = client.delete("/api/projects/saved/101", headers=auth_headers)
    assert delete.status_code == 204


def test_rule_based_matching_algorithm():
    user = {
        "languages": ["Python"],
        "skills": ["FastAPI"],
        "interests": ["education"],
        "experience_level": "beginner",
    }
    repos = [
        {
            "repo_id": 1,
            "name": "unrelated",
            "language": "Rust",
            "topics": ["kernel"],
            "description": "OS kernel",
            "stars": 50000,
        },
        {
            "repo_id": 2,
            "name": "matched",
            "language": "Python",
            "topics": ["education", "fastapi"],
            "description": "Learn FastAPI",
            "stars": 500,
            "pushed_at": "2026-12-15T00:00:00Z",
        },
    ]
    ranked = rank_repositories_for_user(repos, user)
    assert ranked[0]["repo_id"] == 2
    assert ranked[0]["match_score"] > ranked[1]["match_score"]
    assert any("Python" in r for r in ranked[0]["match_reasons"])
