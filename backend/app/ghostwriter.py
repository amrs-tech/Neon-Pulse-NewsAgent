from __future__ import annotations

import re

from .models import NewsItem
from .settings_store import SettingsStore


BANNED_TERMS = ("revolutionizing", "delve")
MAX_WORDS = 150


class DraftValidationError(ValueError):
    pass


def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))


def validate_draft(text: str) -> str:
    lowered = text.lower()
    banned = [term for term in BANNED_TERMS if term in lowered]
    if banned:
        raise DraftValidationError(f"Draft contains banned term(s): {', '.join(banned)}")
    count = word_count(text)
    if count > MAX_WORDS:
        raise DraftValidationError(f"Draft is {count} words; limit is {MAX_WORDS}.")
    return text.strip()


def build_prompt(news_item: NewsItem) -> str:
    return (
        "Act as a tech thought leader. Rewrite this news into a LinkedIn post.\n\n"
        f"Title: {news_item.title}\n"
        f"Summary: {news_item.summary}\n"
        f"Source URL: {news_item.source_url}\n\n"
        "Strict Rules:\n"
        "- No buzzwords like 'revolutionizing' or 'delve'.\n"
        "- Use a conversational, slightly opinionated, human-like tone.\n"
        "- Keep it under 150 words.\n"
        "- End with a subtle question to drive engagement.\n"
        "- Do not invent facts beyond the news item."
    )


class GhostwriterAgent:
    def __init__(self, settings_store: SettingsStore) -> None:
        self.settings_store = settings_store

    async def generate(self, news_item: NewsItem) -> str:
        api_key = self.settings_store.get_gemini_key()
        if not api_key:
            raise RuntimeError("Gemini API key is not configured.")

        try:
            import google.generativeai as genai
        except ImportError as exc:
            raise RuntimeError("google-generativeai is not installed.") from exc

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(self.settings_store.get_gemini_model())
        response = await model.generate_content_async(build_prompt(news_item))
        text = getattr(response, "text", "") or ""
        return validate_draft(text)
