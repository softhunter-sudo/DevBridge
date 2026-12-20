"""FastAPI application entry point."""

from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import close_db, init_indexes
from app.routes import auth, dashboard, issues, mentors, projects, roadmap, users

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database indexes on startup and close connections on shutdown."""
    try:
        init_indexes()
        logger.info("MongoDB indexes initialized.")
    except Exception as exc:
        logger.warning("Could not initialize MongoDB indexes on startup: %s", exc)
    yield
    close_db()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description="Open Source Collaboration & Mentorship Platform",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_url, "http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", tags=["Health"])
    def health_check():
        """Health check endpoint."""
        return {"status": "ok", "service": settings.app_name}

    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(projects.router)
    app.include_router(issues.router)
    app.include_router(roadmap.router)
    app.include_router(mentors.router)
    app.include_router(dashboard.router)

    return app


app = create_app()
