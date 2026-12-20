"""Contribution Learning Roadmap routes with 10 structured lessons."""

from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.database import get_db
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/roadmap", tags=["Learning Roadmap"])

ROADMAP_LESSONS = [
    {
        "id": "lesson-1",
        "order": 1,
        "title": "Understanding Open Source",
        "summary": "Learn what open-source software is, why communities build in the open, and how licenses work.",
        "estimated_minutes": 10,
        "key_takeaways": [
            "Open source means source code is publicly accessible, modifiable, and shareable under a license.",
            "Common licenses include MIT, Apache 2.0, and GPL.",
            "Contributions go beyond code: docs, bug reports, tests, and reviews all matter.",
        ],
    },
    {
        "id": "lesson-2",
        "order": 2,
        "title": "Finding a Repository",
        "summary": "How to evaluate project health, community responsiveness, and beginner-friendly signals.",
        "estimated_minutes": 15,
        "key_takeaways": [
            "Check recent commit activity and issue response times.",
            "Look for 'good first issue' and 'help wanted' labels.",
            "Start with tools or libraries you already use or want to learn.",
        ],
    },
    {
        "id": "lesson-3",
        "order": 3,
        "title": "Reading Project Documentation",
        "summary": "Navigate README.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, and architecture docs.",
        "estimated_minutes": 15,
        "key_takeaways": [
            "Always read CONTRIBUTING.md before writing code.",
            "Check setup instructions, coding style, and commit conventions.",
            "Respect the project's Code of Conduct in all interactions.",
        ],
    },
    {
        "id": "lesson-4",
        "order": 4,
        "title": "Forking a Repository",
        "summary": "Create your own personal copy of an upstream repository on GitHub.",
        "estimated_minutes": 10,
        "key_takeaways": [
            "Forking creates a remote copy under your GitHub account.",
            "Keep your fork's main branch synced with the upstream repository.",
        ],
    },
    {
        "id": "lesson-5",
        "order": 5,
        "title": "Cloning It Locally",
        "summary": "Clone your fork to your machine and configure the upstream remote.",
        "estimated_minutes": 15,
        "key_takeaways": [
            "Use `git clone <your-fork-url>` to download the repository.",
            "Add upstream with `git remote add upstream <original-repo-url>`.",
        ],
    },
    {
        "id": "lesson-6",
        "order": 6,
        "title": "Creating a Branch",
        "summary": "Isolate your work on a descriptive feature or bugfix branch.",
        "estimated_minutes": 10,
        "key_takeaways": [
            "Never commit directly to `main`.",
            "Use clear branch names like `fix/login-validation` or `feat/dark-mode`.",
        ],
    },
    {
        "id": "lesson-7",
        "order": 7,
        "title": "Making Changes",
        "summary": "Write clean, focused code and clear commit messages.",
        "estimated_minutes": 20,
        "key_takeaways": [
            "Keep changes scoped to the issue you are solving.",
            "Write atomic commits with descriptive messages.",
        ],
    },
    {
        "id": "lesson-8",
        "order": 8,
        "title": "Running Tests",
        "summary": "Verify your changes locally using the project's test suite and linters.",
        "estimated_minutes": 15,
        "key_takeaways": [
            "Run existing tests before and after your changes.",
            "Add new tests covering any bug fix or feature you introduce.",
        ],
    },
    {
        "id": "lesson-9",
        "order": 9,
        "title": "Creating a Pull Request",
        "summary": "Push your branch and open a clear, well-documented Pull Request.",
        "estimated_minutes": 15,
        "key_takeaways": [
            "Reference the related issue (e.g., `Closes #42`).",
            "Explain what changed, why, and how you tested it.",
        ],
    },
    {
        "id": "lesson-10",
        "order": 10,
        "title": "Responding to Code Reviews",
        "summary": "Collaborate constructively with maintainers to get your PR merged.",
        "estimated_minutes": 15,
        "key_takeaways": [
            "Treat review feedback as collaborative learning, not personal criticism.",
            "Push follow-up commits to the same branch; the PR updates automatically.",
        ],
    },
]

VALID_LESSON_IDS = {lesson["id"] for lesson in ROADMAP_LESSONS}


class ToggleLessonRequest(BaseModel):
    lesson_id: str
    completed: bool = True


@router.get("/lessons")
def get_roadmap_lessons():
    """Return all 10 structured open-source contribution lessons."""
    return {"lessons": ROADMAP_LESSONS}


@router.get("/progress")
def get_my_progress(current_user: dict = Depends(get_current_user)):
    """Return the authenticated user's completed lesson IDs."""
    db = get_db()
    doc = db.learning_progress.find_one({"user_id": current_user["id"]})
    completed_ids: List[str] = doc.get("completed_lessons", []) if doc else []
    total = len(ROADMAP_LESSONS)
    completed_count = len([lid for lid in completed_ids if lid in VALID_LESSON_IDS])
    percentage = round((completed_count / total) * 100) if total else 0
    return {
        "completed_lessons": completed_ids,
        "completed_count": completed_count,
        "total_lessons": total,
        "percentage": percentage,
    }


@router.post("/progress")
def update_lesson_progress(
    payload: ToggleLessonRequest,
    current_user: dict = Depends(get_current_user),
):
    """Mark a lesson as completed or incomplete."""
    if payload.lesson_id not in VALID_LESSON_IDS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found.",
        )

    db = get_db()
    now = datetime.now(timezone.utc)
    if payload.completed:
        db.learning_progress.update_one(
            {"user_id": current_user["id"]},
            {
                "$addToSet": {"completed_lessons": payload.lesson_id},
                "$set": {"updated_at": now},
            },
            upsert=True,
        )
    else:
        db.learning_progress.update_one(
            {"user_id": current_user["id"]},
            {
                "$pull": {"completed_lessons": payload.lesson_id},
                "$set": {"updated_at": now},
            },
            upsert=True,
        )

    return get_my_progress(current_user)
