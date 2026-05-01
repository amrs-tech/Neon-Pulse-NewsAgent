from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Literal, TypedDict

from pydantic import BaseModel, Field, HttpUrl

BrowserType = Literal["chromium", "firefox"]


class NewsItem(BaseModel):
    id: str
    title: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    source_url: str = Field(min_length=1)
    timestamp: datetime
    source: str = "Hacker News"


class SettingsStatus(BaseModel):
    gemini_key_configured: bool
    linkedin_session_configured: bool
    linkedin_browsers_configured: list[BrowserType] = Field(default_factory=list)
    gemini_model: str = "gemini-1.5-flash"


class GeminiKeyRequest(BaseModel):
    api_key: str = Field(min_length=8)
    model: str = "gemini-1.5-flash"


class DraftRequest(BaseModel):
    news_item: NewsItem


class DraftResponse(BaseModel):
    draft_text: str
    word_count: int


class LinkedInSessionRequest(BaseModel):
    browser_type: BrowserType = "chromium"


class PreparePostRequest(BaseModel):
    approved_text: str = Field(min_length=1, max_length=3000)
    browser_type: BrowserType = "chromium"


class CourierStatus(str, Enum):
    ready_for_manual_posting = "ready_for_manual_posting"
    posted_detected = "posted_detected"


class CourierResult(BaseModel):
    status: CourierStatus
    message: str
    post_url: str | None = None


class AgentFlowState(TypedDict, total=False):
    news_items: list[NewsItem]
    selected_item: NewsItem
    draft_text: str
    approved_text: str
    courier_result: CourierResult


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
