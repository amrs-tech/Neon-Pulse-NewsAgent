from __future__ import annotations

import base64
import hashlib
import json
import secrets
from pathlib import Path
from typing import Any

from .models import BrowserType, SettingsStatus


class SettingsStore:
    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = data_dir or Path(__file__).resolve().parents[1] / "local_data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.settings_path = self.data_dir / "settings.json"
        self.secret_path = self.data_dir / "secret.key"
        self.linkedin_state_path = self.data_dir / "linkedin_state.json"
        self.linkedin_profile_dir = self.data_dir / "linkedin_profile"

    def public_status(self) -> SettingsStatus:
        settings = self._load_settings()
        configured_browsers = self.linkedin_configured_browsers()
        return SettingsStatus(
            gemini_key_configured=bool(settings.get("gemini_api_key")),
            linkedin_session_configured=bool(configured_browsers),
            linkedin_browsers_configured=configured_browsers,
            gemini_model=settings.get("gemini_model", "gemini-1.5-flash"),
        )

    def linkedin_profile_dir_for(self, browser_type: BrowserType) -> Path:
        return self.data_dir / f"linkedin_{browser_type}_profile"

    def linkedin_state_path_for(self, browser_type: BrowserType) -> Path:
        return self.data_dir / f"linkedin_{browser_type}_state.json"

    def linkedin_configured_browsers(self) -> list[BrowserType]:
        configured: list[BrowserType] = []
        for browser_type in ("chromium", "firefox"):
            profile_dir = self.linkedin_profile_dir_for(browser_type)
            state_path = self.linkedin_state_path_for(browser_type)
            if profile_dir.exists() or state_path.exists():
                configured.append(browser_type)

        if self.linkedin_profile_dir.exists() or self.linkedin_state_path.exists():
            configured.append("chromium")

        return sorted(set(configured))

    def save_gemini_key(self, api_key: str, model: str = "gemini-1.5-flash") -> SettingsStatus:
        settings = self._load_settings()
        settings["gemini_api_key"] = api_key.strip()
        settings["gemini_model"] = model.strip() or "gemini-1.5-flash"
        self._save_settings(settings)
        return self.public_status()

    def get_gemini_key(self) -> str | None:
        return self._load_settings().get("gemini_api_key")

    def get_gemini_model(self) -> str:
        return self._load_settings().get("gemini_model", "gemini-1.5-flash")

    def _load_settings(self) -> dict[str, Any]:
        if not self.settings_path.exists():
            return {}
        payload = json.loads(self.settings_path.read_text(encoding="utf-8"))
        encrypted = payload.get("payload")
        if not encrypted:
            return {}
        decoded = base64.b64decode(encrypted.encode("utf-8"))
        plain = self._xor(decoded)
        return json.loads(plain.decode("utf-8"))

    def _save_settings(self, settings: dict[str, Any]) -> None:
        raw = json.dumps(settings, indent=2).encode("utf-8")
        encoded = base64.b64encode(self._xor(raw)).decode("utf-8")
        self.settings_path.write_text(json.dumps({"payload": encoded}, indent=2), encoding="utf-8")

    def _secret(self) -> bytes:
        if not self.secret_path.exists():
            self.secret_path.write_text(secrets.token_hex(32), encoding="utf-8")
        return hashlib.sha256(self.secret_path.read_bytes()).digest()

    def _xor(self, data: bytes) -> bytes:
        key = self._secret()
        return bytes(byte ^ key[index % len(key)] for index, byte in enumerate(data))
