"""GitHub REST API integration service using HTTPX."""

from typing import Any, Dict, List, Optional
import httpx
from fastapi import HTTPException, status

from app.config import get_settings

GITHUB_API_BASE = "https://api.github.com"


def _get_headers() -> Dict[str, str]:
    settings = get_settings()
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "DevBridge-OpenSource-Platform",
    }
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"
    return headers


def _handle_github_response(response: httpx.Response) -> Dict[str, Any]:
    if response.status_code == 403 and "rate limit" in response.text.lower():
        reset_at = response.headers.get("X-RateLimit-Reset", "")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"GitHub API rate limit exceeded. Try again later (reset: {reset_at}).",
        )
    if response.status_code == 404:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requested GitHub resource was not found.",
        )
    if response.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"GitHub API error ({response.status_code}): {response.text[:200]}",
        )
    return response.json()


def normalize_repository(repo: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize a GitHub repository payload into DevBridge's standard shape."""
    owner = repo.get("owner") or {}
    return {
        "repo_id": repo["id"],
        "name": repo.get("name", ""),
        "full_name": repo.get("full_name", ""),
        "description": repo.get("description") or "No description provided.",
        "owner": owner.get("login", ""),
        "owner_avatar": owner.get("avatar_url"),
        "language": repo.get("language") or "Unknown",
        "stars": repo.get("stargazers_count", 0),
        "forks": repo.get("forks_count", 0),
        "open_issues_count": repo.get("open_issues_count", 0),
        "topics": repo.get("topics", []),
        "html_url": repo.get("html_url", ""),
        "updated_at": repo.get("updated_at"),
        "pushed_at": repo.get("pushed_at"),
        "license": (repo.get("license") or {}).get("spdx_id"),
    }


def normalize_issue(issue: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize a GitHub issue payload into DevBridge's standard shape."""
    repo_url = issue.get("repository_url", "")
    repo_full_name = "/".join(repo_url.split("/")[-2:]) if repo_url else ""
    body = issue.get("body") or ""
    preview = (body[:240] + "...") if len(body) > 240 else body
    return {
        "issue_id": issue["id"],
        "number": issue.get("number"),
        "title": issue.get("title", ""),
        "repository": repo_full_name,
        "labels": [
            {"name": lbl.get("name", ""), "color": lbl.get("color", "64748b")}
            for lbl in issue.get("labels", [])
        ],
        "body_preview": preview,
        "state": issue.get("state", "open"),
        "created_at": issue.get("created_at"),
        "html_url": issue.get("html_url", ""),
        "comments": issue.get("comments", 0),
    }


async def search_repositories(
    query: str = "good-first-issues:>1",
    language: Optional[str] = None,
    min_stars: Optional[int] = None,
    sort: str = "stars",
    page: int = 1,
    per_page: int = 12,
) -> Dict[str, Any]:
    """Search public GitHub repositories with optional filters."""
    q_parts: List[str] = [query.strip() or "stars:>50"]
    if language:
        q_parts.append(f"language:{language.strip()}")
    if min_stars is not None and min_stars > 0:
        q_parts.append(f"stars:>={min_stars}")

    params = {
        "q": " ".join(q_parts),
        "sort": sort,
        "order": "desc",
        "page": page,
        "per_page": min(per_page, 30),
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{GITHUB_API_BASE}/search/repositories",
            params=params,
            headers=_get_headers(),
        )
        data = _handle_github_response(resp)

    items = [normalize_repository(r) for r in data.get("items", [])]
    return {
        "total_count": min(data.get("total_count", 0), 1000),
        "page": page,
        "per_page": per_page,
        "items": items,
    }


async def get_repository_details(owner: str, repo: str) -> Dict[str, Any]:
    """Fetch detailed metadata for a single GitHub repository."""
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{GITHUB_API_BASE}/repos/{owner}/{repo}",
            headers=_get_headers(),
        )
        data = _handle_github_response(resp)
    return normalize_repository(data)


async def search_beginner_issues(
    query: str = "",
    language: Optional[str] = None,
    label: str = "good first issue",
    page: int = 1,
    per_page: int = 12,
) -> Dict[str, Any]:
    """Search open beginner-friendly GitHub issues."""
    q_parts: List[str] = ["is:issue", "is:open"]
    if label:
        q_parts.append(f'label:"{label.strip()}"')
    if language:
        q_parts.append(f"language:{language.strip()}")
    if query.strip():
        q_parts.append(query.strip())

    params = {
        "q": " ".join(q_parts),
        "sort": "created",
        "order": "desc",
        "page": page,
        "per_page": min(per_page, 30),
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{GITHUB_API_BASE}/search/issues",
            params=params,
            headers=_get_headers(),
        )
        data = _handle_github_response(resp)

    items = [normalize_issue(i) for i in data.get("items", [])]
    return {
        "total_count": min(data.get("total_count", 0), 1000),
        "page": page,
        "per_page": per_page,
        "items": items,
    }
