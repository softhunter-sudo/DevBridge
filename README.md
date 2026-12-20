# DevBridge — Open Source Collaboration & Mentorship Platform

DevBridge is a full-stack web application designed to help beginner developers discover open-source projects, find suitable contribution opportunities, learn open-source workflows, and connect with experienced mentors.

Built as a portfolio project for the **MLH Fellowship Spring 2027 – Open Source Track**.

## Problem Statement
Many aspiring open-source contributors struggle to find welcoming repositories, understand `good first issue` workflows, and get guidance from experienced maintainers. DevBridge bridges that gap with live GitHub discovery, transparent rule-based project matching, a structured 10-step learning roadmap, and mentor connections.

## Features
- **Authentication & Profiles**: JWT-based email/password auth, GitHub OAuth support, and customizable developer profiles (languages, skills, experience level, interests).
- **Open-Source Project Explorer**: Live GitHub repository search with language, star, and sort filters, plus personal saved-repository collections.
- **Transparent Rule-Based Matching**: Deterministic scoring based on language, topics, skills, experience level, and recent activity—with human-readable match explanations.
- **Beginner Issue Finder**: Search GitHub for `good first issue`, `help wanted`, `documentation`, and `bug` tickets and bookmark them.
- **Contribution Learning Roadmap**: 10 structured lessons covering open-source fundamentals, forking, branching, testing, PRs, and code reviews with progress tracking.
- **Mentor Connect**: Create mentor profiles, browse mentors, send mentorship requests, and accept/reject incoming requests.
- **Personal Dashboard**: Genuine user activity overview with Recharts visualization, saved repositories, bookmarked issues, and roadmap progress.

## Technology Stack
- **Frontend**: React 18, Vite, Tailwind CSS v4, React Router, Axios, Recharts, Lucide Icons
- **Backend**: Python, FastAPI, Pydantic, HTTPX, PyMongo
- **Database**: MongoDB
- **Testing**: Pytest (`mongomock`, `respx`), Vitest, React Testing Library
- **CI/CD**: GitHub Actions

## Architecture Overview
- `backend/app/`: Modular FastAPI application (`routes/`, `services/`, `schemas/`, `utils/`, `database.py`, `config.py`).
- `frontend/src/`: React SPA (`pages/`, `components/`, `layouts/`, `services/api.js`, `context/AuthContext.jsx`).

## Installation & Setup

### 1. Start MongoDB
```bash
docker-compose up -d
```

### 2. Backend Setup
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## Environment Configuration
See `backend/.env.example` for all supported environment variables (`MONGODB_URI`, `SECRET_KEY`, `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, `GITHUB_TOKEN`, `FRONTEND_URL`).

## API Documentation
Once the backend is running, interactive OpenAPI docs are available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Testing
- **Backend** (uses `mongomock` and `respx`—no live DB or GitHub credentials required):
  ```bash
  cd backend
  python -m pytest -v
  ```
- **Frontend**:
  ```bash
  cd frontend
  npm test
  ```

## Screenshots
_Add screenshots of the Landing Page, Project Explorer, Learning Roadmap, and Personal Dashboard here._

## Future Improvements
- Real-time mentorship chat via WebSockets
- GitHub webhook integration for automatic PR tracking
- Team/hackathon project matching

## License
This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.
