from __future__ import annotations

from datetime import datetime, timezone
from html import unescape
import re

import httpx

from .models import NewsItem, utc_now


HN_ALGOLIA_URL = "https://hn.algolia.com/api/v1/search_by_date"
TECH_QUERIES = (
    "AI",
    "artificial intelligence",
    "technology",
    "software",
    "startup",
    "security",
    "programming",
)


def strip_html(value: str | None) -> str:
    if not value:
        return ""
    text = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", unescape(text)).strip()


def normalize_hn_hit(hit: dict) -> NewsItem | None:
    title = hit.get("title") or hit.get("story_title")
    if not title:
        return None

    object_id = str(hit.get("objectID") or hit.get("story_id") or title)
    url = hit.get("url") or hit.get("story_url") or f"https://news.ycombinator.com/item?id={object_id}"
    created_at = hit.get("created_at")
    try:
        timestamp = datetime.fromisoformat(created_at.replace("Z", "+00:00")) if created_at else utc_now()
    except ValueError:
        timestamp = utc_now()

    text = strip_html(hit.get("story_text") or hit.get("comment_text"))
    points = hit.get("points")
    comments = hit.get("num_comments")
    if text:
        summary = text[:280].strip()
    elif points is not None or comments is not None:
        summary = f"Hacker News discussion around {title} with {points or 0} points and {comments or 0} comments."
    else:
        summary = f"Recent Hacker News story: {title}."

    return NewsItem(
        id=object_id,
        title=strip_html(title),
        summary=summary,
        source_url=url,
        timestamp=timestamp.astimezone(timezone.utc),
    )


class ScoutAgent:
    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self.client = client

    async def fetch_top_news(self, limit: int = 5) -> list[NewsItem]:
        own_client = self.client is None
        client = self.client or httpx.AsyncClient(timeout=12)
        try:
            hits: list[dict] = []
            for query in TECH_QUERIES:
                response = await client.get(
                    HN_ALGOLIA_URL,
                    params={
                        "query": query,
                        "tags": "story",
                        "hitsPerPage": 10,
                    },
                )
                response.raise_for_status()
                hits.extend(response.json().get("hits", []))

                if len(hits) >= limit * 3:
                    break
        finally:
            if own_client:
                await client.aclose()

        items: list[NewsItem] = []
        seen: set[str] = set()
        for hit in hits:
            item = normalize_hn_hit(hit)
            if item and item.source_url not in seen:
                seen.add(item.source_url)
                items.append(item)
            if len(items) == limit:
                break
        return items
