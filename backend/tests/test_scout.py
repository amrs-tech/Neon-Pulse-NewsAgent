from app.scout import normalize_hn_hit


def test_normalize_hn_hit_uses_hn_url_when_source_url_missing() -> None:
    item = normalize_hn_hit(
        {
            "objectID": "123",
            "title": "A sparse AI story",
            "created_at": "2026-01-01T00:00:00Z",
            "points": 42,
            "num_comments": 9,
        }
    )

    assert item is not None
    assert item.source_url == "https://news.ycombinator.com/item?id=123"
    assert "42 points" in item.summary


def test_normalize_hn_hit_strips_html_text() -> None:
    item = normalize_hn_hit(
        {
            "objectID": "456",
            "title": "<b>Robotics</b> update",
            "url": "https://example.com/story",
            "story_text": "<p>Robots &amp; chips</p>",
        }
    )

    assert item is not None
    assert item.title == "Robotics update"
    assert item.summary == "Robots & chips"
