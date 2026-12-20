"""Pydantic schemas for authentication and user profiles."""

from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, EmailStr, Field


ExperienceLevel = Literal["beginner", "intermediate", "advanced"]


class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class GitHubOAuthCallback(BaseModel):
    code: str = Field(..., min_length=1)


class UserProfileUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    bio: Optional[str] = Field(None, max_length=500)
    github_username: Optional[str] = Field(None, max_length=100)
    skills: Optional[List[str]] = None
    languages: Optional[List[str]] = None
    experience_level: Optional[ExperienceLevel] = None
    interests: Optional[List[str]] = None


class UserResponse(BaseModel):
    id: str
    name: str
    email: Optional[str] = None
    bio: str = ""
    github_username: Optional[str] = None
    avatar_url: Optional[str] = None
    skills: List[str] = []
    languages: List[str] = []
    experience_level: ExperienceLevel = "beginner"
    interests: List[str] = []
    created_at: Optional[datetime] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
