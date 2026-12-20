"""Transparent rule-based repository matching engine.

Note: This module intentionally uses deterministic, explainable rules rather than
machine learning, so users understand exactly why each project is recommended.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List


def score_repository_for_user(repo: Dict[str, Any], user: Dict[str, Any]) -> Dict[str, Any]:
    """Compute a 0-100 match score and human-readable reasons for a repository."""
    score = 0
    reasons: List[str] = []

    user_languages = {lang.lower() for lang in user.get("languages", []) if lang}
    user_skills = {skill.lower() for skill in user.get("skills", []) if skill}
    user_interests = {interest.lower() for interest in user.get("interests", []) if interest}
    experience = user.get("experience_level", "beginner")

    repo_lang = (repo.get("language") or "").lower()
    repo_topics = {t.lower() for t in repo.get("topics", []) if t}
    repo_desc = (repo.get("description") or "").lower()

    # 1. Language match (+35)
    if repo_lang and repo_lang in user_languages:
        score += 35
        reasons.append(f"Matches your preferred language ({repo.get('language')})")

    # 2. Topic / interest overlap (+25)
    interest_matches = repo_topics.intersection(user_interests)
    if interest_matches:
        score += min(25, len(interest_matches) * 12)
        reasons.append(f"Aligns with your interests: {', '.join(sorted(interest_matches))}")

    # 3. Technical skill match in topics or description (+20)
    skill_matches = [
        s for s in user_skills if s in repo_topics or s in repo_desc
    ]
    if skill_matches:
        score += min(20, len(skill_matches) * 10)
        reasons.append(f"Uses your skills: {', '.join(sorted(skill_matches)[:3])}")

    # 4. Experience-level suitability (+10)
    stars = repo.get("stars", 0)
    if experience == "beginner" and 50 <= stars <= 15000:
        score += 10
        reasons.append("Accessible community size for first-time contributors")
    elif experience == "intermediate" and stars >= 200:
        score += 10
        reasons.append("Active mid-to-large codebase suited for intermediate contributors")
    elif experience == "advanced" and stars >= 1000:
        score += 10
        reasons.append("Established high-impact repository")

    # 5. Recent activity (+10)
    pushed_at = repo.get("pushed_at") or repo.get("updated_at")
    if pushed_at:
        try:
            dt = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
            days_ago = (datetime.now(timezone.utc) - dt).days
            if days_ago <= 30:
                score += 10
                reasons.append("Actively maintained (updated within the last 30 days)")
        except ValueError:
            pass

    if not reasons:
        reasons.append("Popular open-source repository with active community")

    return {
        **repo,
        "match_score": min(score, 100),
        "match_reasons": reasons,
    }


def rank_repositories_for_user(
    repos: List[Dict[str, Any]], user: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """Score and sort repositories from highest to lowest match score."""
    scored = [score_repository_for_user(r, user) for r in repos]
    scored.sort(key=lambda r: (r["match_score"], r.get("stars", 0)), reverse=True)
    return scored
