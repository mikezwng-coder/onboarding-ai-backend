from datetime import datetime
from typing import Literal, Optional

from pydantic import AliasChoices, BaseModel, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    company: Optional[str] = None
    role: Optional[str] = None


class SignInRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    company: Optional[str] = None
    role: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    company: Optional[str]
    role: Optional[str]
    is_profile_complete: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatMessageResponse(BaseModel):
    id: int
    user_id: int
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatSendRequest(BaseModel):
    """Accepts `message` or legacy `content` in JSON for compatibility."""

    message: str = Field(
        ...,
        min_length=1,
        validation_alias=AliasChoices("message", "content"),
    )

    @field_validator("message", mode="before")
    @classmethod
    def strip_message(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip()
        return v


class ChatSendResponse(BaseModel):
    user_message: ChatMessageResponse
    assistant_message: ChatMessageResponse
    updated_profile: UserResponse
    is_profile_complete: bool


class ArticleResponse(BaseModel):
    id: int
    title: str
    summary: str
    content: str
    tags: str
    created_at: datetime

    model_config = {"from_attributes": True}


class RecommendedArticleBrief(BaseModel):
    """Article fields returned in the recommendations list (no full body)."""

    id: int
    title: str
    summary: str
    tags: list[str]


class RecommendationsResponse(BaseModel):
    user_id: int
    role: Optional[str] = None
    matched_tags: list[str]
    recommendations: list[RecommendedArticleBrief]
    all_articles: list[RecommendedArticleBrief]


class SeedArticlesResponse(BaseModel):
    inserted: int
    total: int
