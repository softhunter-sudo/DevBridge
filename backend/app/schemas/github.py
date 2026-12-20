"""Pydantic schemas for GitHub projects, saved repos, and bookmarked issues."""

from typing import List, Optional
from pydantic import BaseModel, Field


class SaveRepositoryRequest(BaseModel):
    repo_id: int
    name: str
    full_name: str
    description: str = ""
    owner: str
    language: str = "Unknown"
    stars: int = 0
    forks: int = 0
    html_url: str
    updated_at: Optional[str] = None


class BookmarkIssueRequest(BaseModel):
    issue_id: int
    number: Optional[int] = None
    title: str
    repository: str
    labels: List[dict] = Field(default_factory=list)
    body_preview: str = ""
    state: str = "open"
    created_at: Optional[str] = None
    html_url: str
