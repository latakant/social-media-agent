from enum import Enum
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class Platform(str, Enum):
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    INSTAGRAM = "instagram"
    THREADS = "threads"


class Tone(str, Enum):
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    INSPIRATIONAL = "inspirational"
    EDUCATIONAL = "educational"
    HUMOROUS = "humorous"


class ContentPlan(BaseModel):
    topic: str
    platform: Platform
    tone: Tone
    hook: str
    key_points: list[str]
    cta: str
    hashtags: list[str] = Field(default_factory=list)


class ResearchResult(BaseModel):
    topic: str
    summary: str
    key_facts: list[str]
    sources: list[str] = Field(default_factory=list)


class Draft(BaseModel):
    id: str
    platform: Platform
    content: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    plan: ContentPlan | None = None


class ReviewResult(BaseModel):
    score: int = Field(ge=0, le=10)
    strengths: list[str]
    improvements: list[str]
    approved: bool


class Post(BaseModel):
    id: str
    topic: str = ""
    platform: Platform
    content: str
    status: str = "draft"
    published_at: datetime | None = None
    review: ReviewResult | None = None


class ContentState(BaseModel):
    topic: str
    platform: Platform
    draft: str = ""
