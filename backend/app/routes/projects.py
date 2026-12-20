"""Project Explorer, Recommendations, and Saved Repositories routes."""

from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo.errors import DuplicateKeyError

from app.database import get_db
from app.schemas.github import SaveRepositoryRequest
from app.services.github_service import get_repository_details, search_repositories
from app.services.matching_service import rank_repositories_for_user
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/projects", tags=["Projects"])


@router.get("/search")
async def explore_projects(
    query: str = Query("good-first-issues:>1", description="Search query"),
    language: Optional[str] = Query(None, description="Programming language filter"),
    min_stars: Optional[int] = Query(None, ge=0, description="Minimum stars"),
    sort: str = Query("stars", pattern="^(stars|updated|forks)$"),
    page: int = Query(1, ge=1, le=50),
    per_page: int = Query(12, ge=1, le=30),
):
    """Search public GitHub repositories."""
    return await search_repositories(
        query=query,
        language=language,
        min_stars=min_stars,
        sort=sort,
        page=page,
        per_page=per_page,
    )


@router.get("/recommended")
async def recommended_projects(current_user: dict = Depends(get_current_user)):
    """Recommend repositories tailored to the user's profile using rule-based matching."""
    languages = current_user.get("languages", [])
    interests = current_user.get("interests", [])

    primary_lang = languages[0] if languages else None
    query_terms = ["good-first-issues:>1"]
    if interests:
        query_terms.append(interests[0])

    data = await search_repositories(
        query=" ".join(query_terms),
        language=primary_lang,
        sort="stars",
        page=1,
        per_page=15,
    )
    ranked = rank_repositories_for_user(data["items"], current_user)
    return {
        "algorithm": "transparent-rule-based-v1",
        "items": ranked[:10],
    }


@router.get("/saved")
def get_saved_repositories(current_user: dict = Depends(get_current_user)):
    """List repositories saved by the current user."""
    db = get_db()
    docs = list(
        db.saved_repositories.find({"user_id": current_user["id"]}).sort("saved_at", -1)
    )
    for doc in docs:
        doc["id"] = str(doc.pop("_id"))
    return {"items": docs}


@router.post("/saved", status_code=status.HTTP_201_CREATED)
def save_repository(
    payload: SaveRepositoryRequest,
    current_user: dict = Depends(get_current_user),
):
    """Save a repository to the user's collection."""
    db = get_db()
    doc = {
        **payload.model_dump(),
        "user_id": current_user["id"],
        "saved_at": datetime.now(timezone.utc),
    }
    try:
        result = db.saved_repositories.insert_one(doc)
        doc["id"] = str(result.inserted_id)
        doc.pop("_id", None)
        return doc
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Repository is already in your saved collection.",
        )


@router.delete("/saved/{repo_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_saved_repository(
    repo_id: int,
    current_user: dict = Depends(get_current_user),
):
    """Remove a repository from the user's saved collection."""
    db = get_db()
    result = db.saved_repositories.delete_one(
        {"user_id": current_user["id"], "repo_id": repo_id}
    )
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved repository not found.",
        )


@router.get("/{owner}/{repo}")
async def project_details(owner: str, repo: str):
    """Get detailed information for a specific GitHub repository."""
    return await get_repository_details(owner, repo)
