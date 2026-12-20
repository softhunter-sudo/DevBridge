"""MongoDB connection management and index initialization."""

from typing import Optional
from pymongo import ASCENDING, MongoClient
from pymongo.database import Database

from app.config import get_settings

_client: Optional[MongoClient] = None
_db: Optional[Database] = None


def get_client() -> MongoClient:
    """Return or initialize the singleton MongoClient."""
    global _client
    if _client is None:
        settings = get_settings()
        _client = MongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000)
    return _client


def get_db() -> Database:
    """Return the application MongoDB database instance."""
    global _db
    if _db is None:
        settings = get_settings()
        _db = get_client()[settings.mongodb_db_name]
    return _db


def set_db(db: Database) -> None:
    """Override the database instance (used in testing)."""
    global _db
    _db = db


def init_indexes(db: Optional[Database] = None) -> None:
    """Create required MongoDB indexes to enforce uniqueness and query speed."""
    target_db = db if db is not None else get_db()

    # Users
    target_db.users.create_index([("email", ASCENDING)], unique=True, sparse=True)
    target_db.users.create_index([("github_id", ASCENDING)], unique=True, sparse=True)

    # Saved repositories (prevent duplicates per user)
    target_db.saved_repositories.create_index(
        [("user_id", ASCENDING), ("repo_id", ASCENDING)], unique=True
    )

    # Bookmarked issues (prevent duplicates per user)
    target_db.bookmarked_issues.create_index(
        [("user_id", ASCENDING), ("issue_id", ASCENDING)], unique=True
    )

    # Learning progress (one document per user)
    target_db.learning_progress.create_index([("user_id", ASCENDING)], unique=True)

    # Mentor profiles (one profile per user)
    target_db.mentor_profiles.create_index([("user_id", ASCENDING)], unique=True)

    # Mentorship requests
    target_db.mentorship_requests.create_index([("mentee_id", ASCENDING)])
    target_db.mentorship_requests.create_index([("mentor_id", ASCENDING)])


def close_db() -> None:
    """Close the MongoDB client connection."""
    global _client, _db
    if _client is not None:
        _client.close()
        _client = None
        _db = None
