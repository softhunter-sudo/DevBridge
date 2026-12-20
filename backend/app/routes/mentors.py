"""Mentor Connect routes: mentor profiles, directory, and mentorship requests."""

from datetime import datetime, timezone
from typing import Optional
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.database import get_db
from app.schemas.mentor import (
    MentorProfileUpsert,
    MentorshipRequestAction,
    MentorshipRequestCreate,
)
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/mentors", tags=["Mentors"])


@router.get("")
def list_mentors(
    skill: Optional[str] = Query(None, description="Filter by skill"),
    available_only: bool = Query(True),
):
    """Browse available mentors."""
    db = get_db()
    query: dict = {}
    if available_only:
        query["is_available"] = True
    if skill:
        query["skills"] = {"$regex": skill.strip(), "$options": "i"}

    mentors = list(db.mentor_profiles.find(query).sort("updated_at", -1))
    for m in mentors:
        m["id"] = str(m.pop("_id"))
    return {"items": mentors}


@router.post("/profile", status_code=status.HTTP_200_OK)
def upsert_mentor_profile(
    payload: MentorProfileUpsert,
    current_user: dict = Depends(get_current_user),
):
    """Create or update the authenticated user's mentor profile."""
    db = get_db()
    now = datetime.now(timezone.utc)
    doc = {
        "user_id": current_user["id"],
        "name": current_user.get("name", "Developer"),
        "github_username": current_user.get("github_username"),
        "avatar_url": current_user.get("avatar_url"),
        **payload.model_dump(),
        "updated_at": now,
    }
    db.mentor_profiles.update_one(
        {"user_id": current_user["id"]},
        {"$set": doc, "$setOnInsert": {"created_at": now}},
        upsert=True,
    )
    saved = db.mentor_profiles.find_one({"user_id": current_user["id"]})
    saved["id"] = str(saved.pop("_id"))
    return saved


@router.get("/requests/me")
def get_my_mentorship_requests(current_user: dict = Depends(get_current_user)):
    """Get incoming (as mentor) and outgoing (as mentee) mentorship requests."""
    db = get_db()
    uid = current_user["id"]
    outgoing = list(
        db.mentorship_requests.find({"mentee_id": uid}).sort("created_at", -1)
    )
    incoming = list(
        db.mentorship_requests.find({"mentor_id": uid}).sort("created_at", -1)
    )
    for req in outgoing + incoming:
        req["id"] = str(req.pop("_id"))

    return {"outgoing": outgoing, "incoming": incoming}


@router.post("/requests", status_code=status.HTTP_201_CREATED)
def send_mentorship_request(
    payload: MentorshipRequestCreate,
    current_user: dict = Depends(get_current_user),
):
    """Send a mentorship request to a mentor."""
    if payload.mentor_user_id == current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot send a mentorship request to yourself.",
        )

    db = get_db()
    mentor = db.mentor_profiles.find_one({"user_id": payload.mentor_user_id})
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found.",
        )

    existing_pending = db.mentorship_requests.find_one(
        {
            "mentee_id": current_user["id"],
            "mentor_id": payload.mentor_user_id,
            "status": "pending",
        }
    )
    if existing_pending:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have a pending request with this mentor.",
        )

    now = datetime.now(timezone.utc)
    doc = {
        "mentee_id": current_user["id"],
        "mentee_name": current_user.get("name", "Developer"),
        "mentor_id": payload.mentor_user_id,
        "mentor_name": mentor.get("name", "Mentor"),
        "goal": payload.goal.strip(),
        "message": payload.message.strip(),
        "status": "pending",
        "created_at": now,
        "updated_at": now,
    }
    result = db.mentorship_requests.insert_one(doc)
    doc["id"] = str(result.inserted_id)
    doc.pop("_id", None)
    return doc


@router.patch("/requests/{request_id}")
def respond_to_mentorship_request(
    request_id: str,
    payload: MentorshipRequestAction,
    current_user: dict = Depends(get_current_user),
):
    """Accept or reject an incoming mentorship request."""
    db = get_db()
    try:
        oid = ObjectId(request_id) if ObjectId.is_valid(request_id) else request_id
    except Exception:
        oid = request_id

    req = db.mentorship_requests.find_one({"_id": oid})
    if not req:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentorship request not found.",
        )
    if req["mentor_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the recipient mentor can respond to this request.",
        )

    now = datetime.now(timezone.utc)
    db.mentorship_requests.update_one(
        {"_id": oid},
        {"$set": {"status": payload.status, "updated_at": now}},
    )
    updated = db.mentorship_requests.find_one({"_id": oid})
    updated["id"] = str(updated.pop("_id"))
    return updated
