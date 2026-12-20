"""Beginner Issue Finder and Issue Bookmarking routes."""

from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo.errors import DuplicateKeyError

from app.database import get_db
from app.schemas.github import BookmarkIssueRequest
from app.services.github_service import search_beginner_issues
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/issues", tags=["Issues"])


@router.get("/search")
async def find_beginner_issues(
    query: str = Query("", description="Keyword search"),
    language: Optional[str] = Query(None, description="Language filter"),
    label: str = Query("good first issue", description="GitHub issue label"),
    page: int = Query(1, ge=1, le=50),
    per_page: int = Query(12, ge=1, le=30),
):
    """Search GitHub for beginner-friendly issues."""
    return await search_beginner_issues(
        query=query,
        language=language,
        label=label,
        page=page,
        per_page=per_page,
    )


@router.get("/bookmarks")
def get_bookmarked_issues(current_user: dict = Depends(get_current_user)):
    """List issues bookmarked by the current user."""
    db = get_db()
    docs = list(
        db.bookmarked_issues.find({"user_id": current_user["id"]}).sort("bookmarked_at", -1)
    )
    for doc in docs:
        doc["id"] = str(doc.pop("_id"))
    return {"items": docs}


@router.post("/bookmarks", status_code=status.HTTP_201_CREATED)
def bookmark_issue(
    payload: BookmarkIssueRequest,
    current_user: dict = Depends(get_current_user),
):
    """Bookmark an issue for later."""
    db = get_db()
    doc = {
        **payload.model_dump(),
        "user_id": current_user["id"],
        "bookmarked_at": datetime.now(timezone.utc),
    }
    try:
        result = db.bookmarked_issues.insert_one(doc)
        doc["id"] = str(result.inserted_id)
        doc.pop("_id", None)
        return doc
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Issue is already bookmarked.",
        )


@router.delete("/bookmarks/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_bookmarked_issue(
    issue_id: int,
    current_user: dict = Depends(get_current_user),
):
    """Remove a bookmarked issue."""
    db = get_db()
    result = db.bookmarked_issues.delete_one(
        {"user_id": current_user["id"], "issue_id": issue_id}
    )
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bookmarked issue not found.",
        )
