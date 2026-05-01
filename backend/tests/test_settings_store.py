from pathlib import Path

from app.settings_store import SettingsStore


def test_settings_status_never_exposes_secret(tmp_path: Path) -> None:
    store = SettingsStore(tmp_path)
    status = store.save_gemini_key("secret-gemini-key", "gemini-1.5-flash")

    assert status.gemini_key_configured is True
    assert not hasattr(status, "api_key")
    assert "secret-gemini-key" not in store.settings_path.read_text(encoding="utf-8")
    assert store.get_gemini_key() == "secret-gemini-key"
