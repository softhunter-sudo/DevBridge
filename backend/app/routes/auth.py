"""Authentication routes: registration, login, and GitHub OAuth."""

from datetime import datetime, timezone
import httpx
from fastapi import APIRouter, HTTPException, status

from app.config import get_settings
from app.database import get_db
from app.schemas.user import (
    GitHubOAuthCallback,
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.utils.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def _serialize_user(user_doc: dict) -> UserResponse:
    return UserResponse(
        id=str(user_doc["_id"]),
        name=user_doc.get("name", ""),
        email=user_doc.get("email"),
        bio=user_doc.get("bio", ""),
        github_username=user_doc.get("github_username"),
        avatar_url=user_doc.get("avatar_url"),
        skills=user_doc.get("skills", []),
        languages=user_doc.get("languages", []),
        experience_level=user_doc.get("experience_level", "beginner"),
        interests=user_doc.get("interests", []),
        created_at=user_doc.get("created_at"),
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister):
    """Register a new user with email and password."""
    db = get_db()
    existing = db.users.find_one({"email": payload.email.lower()})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    now = datetime.now(timezone.utc)
    user_doc = {
        "name": payload.name.strip(),
        "email": payload.email.lower(),
        "password_hash": hash_password(payload.password),
        "bio": "",
        "github_username": None,
        "github_id": None,
        "avatar_url": None,
        "skills": [],
        "languages": [],
        "experience_level": "beginner",
        "interests": [],
        "created_at": now,
        "updated_at": now,
    }
    result = db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id

    token = create_access_token(str(result.inserted_id))
    return TokenResponse(access_token=token, user=_serialize_user(user_doc))


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin):
    """Authenticate a user with email and password."""
    db = get_db()
    user = db.users.find_one({"email": payload.email.lower()})
    if not user or not user.get("password_hash"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token(str(user["_id"]))
    return TokenResponse(access_token=token, user=_serialize_user(user))


@router.get("/github/url")
def github_oauth_url():
    """Return the GitHub OAuth authorization URL if configured."""
    settings = get_settings()
    if not settings.github_client_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GitHub OAuth is not configured on this server.",
        )
    url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={settings.github_client_id}"
        f"&redirect_uri={settings.github_redirect_uri}"
        f"&scope=read:user user:email"
    )
    return {"url": url}


@router.post("/github/callback", response_model=TokenResponse)
async def github_oauth_callback(payload: GitHubOAuthCallback):
    """Exchange a GitHub OAuth code for an access token and sign in or register the user."""
    settings = get_settings()
    if not settings.github_client_id or not settings.github_client_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GitHub OAuth is not configured on this server.",
        )

    async with httpx.AsyncClient(timeout=15.0) as client:
        token_resp = await client.post(
            "https://github.com/login/oauth/access_token",
            json={
                "client_id": settings.github_client_id,
                "client_secret": settings.github_client_secret,
                "code": payload.code,
                "redirect_uri": settings.github_redirect_uri,
            },
            headers={"Accept": "application/json"},
        )
        if token_resp.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Failed to exchange GitHub OAuth code.",
            )
        token_data = token_resp.json()
        gh_access_token = token_data.get("access_token")
        if not gh_access_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=token_data.get("error_description", "Invalid GitHub OAuth code."),
            )

        user_resp = await client.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {gh_access_token}",
                "Accept": "application/vnd.github+json",
            },
        )
        if user_resp.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Failed to fetch GitHub user profile.",
            )
        gh_user = user_resp.json()

    github_id = str(gh_user["id"])
    db = get_db()
    user = db.users.find_one({"github_id": github_id})

    now = datetime.now(timezone.utc)
    if not user:
        user_doc = {
            "name": gh_user.get("name") or gh_user.get("login", "GitHub User"),
            "email": gh_user.get("email"),
            "password_hash": None,
            "bio": gh_user.get("bio") or "",
            "github_username": gh_user.get("login"),
            "github_id": github_id,
            "avatar_url": gh_user.get("avatar_url"),
            "skills": [],
            "languages": [],
            "experience_level": "beginner",
            "interests": [],
            "created_at": now,
            "updated_at": now,
        }
        result = db.users.insert_one(user_doc)
        user_doc["_id"] = result.inserted_id
        user = user_doc
    else:
        db.users.update_one(
            {"_id": user["_id"]},
            {
                "$set": {
                    "github_username": gh_user.get("login"),
                    "avatar_url": gh_user.get("avatar_url"),
                    "updated_at": now,
                }
            },
        )
        user = db.users.find_one({"_id": user["_id"]})

    token = create_access_token(str(user["_id"]))
    return TokenResponse(access_token=token, user=_serialize_user(user))
