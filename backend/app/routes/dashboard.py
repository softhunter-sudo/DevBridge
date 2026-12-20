"""Personal Dashboard aggregation route."""

from fastapi import APIRouter, Depends

from app.database import get_db
from app.routes.auth import _serialize_user
from app.routes.roadmap import ROADMAP_LESSONS, VALID_LESSON_IDS
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("")
def get_dashboard_summary(current_user: dict = Depends(get_current_user)):
    """Aggregate genuine user activity and saved items for the personal dashboard."""
    db = get_db()
    uid = current_user["id"]

    saved_repos = list(
        db.saved_repositories.find({"user_id": uid}).sort("saved_at", -1).limit(5)
    )
    for r in saved_repos:
        r["id"] = str(r.pop("_id"))

    bookmarked_issues = list(
        db.bookmarked_issues.find({"user_id": uid}).sort("bookmarked_at", -1).limit(5)
    )
    for i in bookmarked_issues:
        i["id"] = str(i.pop("_id"))

    progress_doc = db.learning_progress.find_one({"user_id": uid})
    completed_ids = progress_doc.get("completed_lessons", []) if progress_doc else []
    completed_count = len([lid for lid in completed_ids if lid in VALID_LESSON_IDS])
    total_lessons = len(ROADMAP_LESSONS)

    outgoing_requests = list(
        db.mentorship_requests.find({"mentee_id": uid}).sort("created_at", -1).limit(5)
    )
    incoming_requests = list(
        db.mentorship_requests.find({"mentor_id": uid}).sort("created_at", -1).limit(5)
    )
    for req in outgoing_requests + incoming_requests:
        req["id"] = str(req.pop("_id"))

    return {
        "user": _serialize_user(current_user),
        "stats": {
            "saved_repositories_count": db.saved_repositories.count_documents({"user_id": uid}),
            "bookmarked_issues_count": db.bookmarked_issues.count_documents({"user_id": uid}),
            "completed_lessons_count": completed_count,
            "total_lessons_count": total_lessons,
            "roadmap_percentage": round((completed_count / total_lessons) * 100)
            if total_lessons
            else 0,
            "mentorship_requests_count": len(outgoing_requests) + len(incoming_requests),
        },
        "saved_repositories": saved_repos,
        "bookmarked_issues": bookmarked_issues,
        "mentorship_requests": {
            "outgoing": outgoing_requests,
            "incoming": incoming_requests,
        },
    }
