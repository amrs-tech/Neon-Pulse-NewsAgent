import pytest

from app.ghostwriter import DraftValidationError, validate_draft


def test_validate_draft_rejects_banned_terms() -> None:
    with pytest.raises(DraftValidationError):
        validate_draft("This is revolutionizing how teams delve into AI.")


def test_validate_draft_rejects_overlong_text() -> None:
    with pytest.raises(DraftValidationError):
        validate_draft("word " * 151)


def test_validate_draft_accepts_short_human_text() -> None:
    draft = "This feels practical, not flashy. The useful question is whether teams will actually adopt it?"

    assert validate_draft(draft) == draft
