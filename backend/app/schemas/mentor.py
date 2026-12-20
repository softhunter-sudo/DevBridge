"""Pydantic schemas for Mentor Connect."""

from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class MentorProfileUpsert(BaseModel):
    headline: str = Field(..., min_length=5, max_length=140)
    bio: str = Field(..., min_length=10, max_length=1000)
    skills: List[str] = Field(default_factory=list)
    expertise_areas: List[str] = Field(default_factory=list)
    languages: List[str] = Field(default_factory=list)
    is_available: bool = True


class MentorshipRequestCreate(BaseModel):
    mentor_user_id: str
    message: str = Field(..., min_length=10, max_length=600)
    goal: str = Field(..., min_length=3, max_length=200)


class MentorshipRequestAction(BaseModel):
    status: Literal["accepted", "rejected"]
