"""User profile routes."""

from datetime import datetime, timezone
from bson import ObjectId
from fastapi import APIRouter, Depends

from app.database import get_db
from app.routes.auth import _serialize_user
from app.schemas.user import UserProfileUpdate, UserResponse
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: dict = Depends(get_current_user)):
    """Return the authenticated user's profile."""
    return _serialize_user(current_user)


@router.put("/me", response_model=UserResponse)
def update_my_profile(
    payload: UserProfileUpdate,
    current_user: dict = Depends(get_current_user),
):
    """Update the authenticated user's profile, skills, languages, and interests."""
    db = get_db()
    updates = {k: v for k, v in payload.model_dump(exclude_unset=True).items()}
    if updates:
        updates["updated_at"] = datetime.now(timezone.utc)
        user_oid = (
            ObjectId(current_user["id"])
            if ObjectId.is_valid(current_user["id"])
            else current_user["id"]
        )
        db.users.update_one({"_id": user_oid}, {"$set": updates})

    updated_user = db.users.find_one({"_id": current_user["_id"]})
    return _serialize_user(updated_user)
