from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from .models import BrowserType, CourierResult, CourierStatus
from .settings_store import SettingsStore


class CourierAgent:
    def __init__(self, settings_store: SettingsStore) -> None:
        self.settings_store = settings_store

    async def setup_session(self, browser_type: BrowserType = "chromium") -> CourierResult:
        return await asyncio.to_thread(self._run_playwright_sync, True, "", browser_type)

    async def prepare_post(self, approved_text: str, browser_type: BrowserType = "chromium") -> CourierResult:
        return await asyncio.to_thread(self._run_playwright_sync, False, approved_text, browser_type)

    def _run_playwright_sync(
        self,
        login_only: bool,
        approved_text: str = "",
        browser_type: BrowserType = "chromium",
    ) -> CourierResult:
        self._ensure_subprocess_event_loop_policy()

        try:
            from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
            from playwright.sync_api import sync_playwright
        except ImportError as exc:
            raise RuntimeError("playwright is not installed.") from exc

        state_path = self.settings_store.linkedin_state_path_for(browser_type)
        profile_dir = self.settings_store.linkedin_profile_dir_for(browser_type)
        profile_dir.mkdir(parents=True, exist_ok=True)

        with sync_playwright() as p:
            browser_launcher = getattr(p, browser_type)
            launch_options = {
                "user_data_dir": str(profile_dir),
                "headless": False,
                "viewport": {"width": 1440, "height": 1050},
                "screen": {"width": 1440, "height": 1050},
            }
            if browser_type == "chromium":
                launch_options["args"] = [
                    "--disable-blink-features=AutomationControlled",
                    "--window-size=1440,1050",
                ]

            context = browser_launcher.launch_persistent_context(**launch_options)
            page = context.pages[0] if context.pages else context.new_page()
            self._goto_linkedin(page, PlaywrightTimeoutError)
            existing_post_urls = self._current_post_urls(page)

            if login_only:
                page.wait_for_timeout(90000)
                self._save_state_marker(context, state_path)
                context.close()
                return CourierResult(
                    status=CourierStatus.ready_for_manual_posting,
                    message=f"LinkedIn {browser_type} session window closed and local profile saved. Re-run setup if LinkedIn asks for login again.",
                )

            self._open_composer(page, PlaywrightTimeoutError)
            self._fill_composer(page, approved_text, PlaywrightTimeoutError)
            self._save_state_marker(context, state_path)

            post_url = self._detect_new_post_url(page, existing_post_urls)
            context.close()
            if post_url:
                return CourierResult(
                    status=CourierStatus.posted_detected,
                    message="Detected a LinkedIn post URL after user action.",
                    post_url=post_url,
                )
            return CourierResult(
                status=CourierStatus.ready_for_manual_posting,
                message="LinkedIn composer is filled and the Post button has been brought into view when possible. The local app opens the live post only after it detects a submitted LinkedIn URL.",
            )

    def _goto_linkedin(self, page, timeout_error) -> None:
        try:
            page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=45000)
        except timeout_error:
            page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded", timeout=45000)

    def _save_state_marker(self, context, state_path: Path) -> None:
        try:
            context.storage_state(path=str(state_path))
        except Exception:
            state_path.write_text('{"status":"profile_saved"}', encoding="utf-8")

    def _open_composer(self, page, timeout_error) -> None:
        if "login" in page.url.lower():
            raise RuntimeError("LinkedIn is still on the login page. Run Setup Session, complete login/2FA, then try again.")

        selectors = [
            "button:has-text('Start a post')",
            "button[aria-label*='Start a post']",
            "div[role='button']:has-text('Start a post')",
        ]
        for selector in selectors:
            try:
                page.locator(selector).first.click(timeout=8000)
                return
            except timeout_error:
                continue
        raise RuntimeError("Could not find LinkedIn's Start a post button.")

    def _fill_composer(self, page, approved_text: str, timeout_error) -> None:
        selectors = [
            "div[role='textbox']",
            "div[contenteditable='true']",
        ]
        for selector in selectors:
            try:
                editor = page.locator(selector).first
                editor.click(timeout=8000)
                page.keyboard.insert_text(approved_text)
                self._bring_post_button_into_view(page, timeout_error)
                return
            except timeout_error:
                continue
        raise RuntimeError("Could not find LinkedIn's post editor.")

    def _bring_post_button_into_view(self, page, timeout_error) -> None:
        selectors = [
            "button:has-text('Post')",
            "button[aria-label='Post']",
            "button[aria-label*='Post']",
            ".share-actions__primary-action button",
        ]
        page.keyboard.press("End")
        page.mouse.wheel(0, 900)
        for selector in selectors:
            try:
                button = page.locator(selector).last
                button.scroll_into_view_if_needed(timeout=5000)
                button.hover(timeout=5000)
                return
            except timeout_error:
                continue

    def _current_post_urls(self, page) -> set[str]:
        links = page.locator("a[href*='/feed/update/']").evaluate_all(
            "(nodes) => nodes.map((node) => node.href)"
        )
        return set(links)

    def _detect_new_post_url(self, page, existing_post_urls: set[str]) -> str | None:
        for _ in range(80):
            new_links = self._current_post_urls(page) - existing_post_urls
            if new_links:
                return sorted(new_links)[0]
            page.wait_for_timeout(1500)
        return None

    def _ensure_subprocess_event_loop_policy(self) -> None:
        if sys.platform != "win32":
            return

        proactor_policy = getattr(asyncio, "WindowsProactorEventLoopPolicy", None)
        if proactor_policy is None:
            return

        current_policy = asyncio.get_event_loop_policy()
        if not isinstance(current_policy, proactor_policy):
            asyncio.set_event_loop_policy(proactor_policy())
