"""Browser management for Playwright-based automation."""

from __future__ import annotations

import sys
import os
from pathlib import Path
from contextlib import contextmanager
from typing import Generator

# 确保项目根目录在 sys.path 中
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from loguru import logger
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page

from boss.cookies import load_cookies, save_cookies


BOSS_BASE_URL = "https://www.zhipin.com"


@contextmanager
def create_browser(headless: bool = True) -> Generator[tuple[Browser, BrowserContext, Page], None, None]:
    """Create a browser instance with cookies loaded.

    Yields:
        (browser, context, page) tuple
    """
    proxy = os.environ.get("BOSS_PROXY")

    with sync_playwright() as p:
        launch_args = [
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
        ]
        browser = p.chromium.launch(
            headless=headless,
            args=launch_args,
        )

        context_options: dict = {
            "viewport": {"width": 1440, "height": 900},
            "user_agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
        }

        if proxy:
            context_options["proxy"] = {"server": proxy}
            logger.info("Using proxy for browser")

        context = browser.new_context(**context_options)

        # Load cookies if available
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            logger.info(f"Cookies loaded into browser context: {len(cookies)} cookies")
            domains = set(c.get("domain", "") for c in cookies)
            logger.info(f"Cookie domains: {domains}")
        else:
            logger.warning("No cookies found — please run login.py first")

        # Anti-detection
        context.add_init_script(
            """
            // Hide webdriver
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});

            // Fake plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => {
                    const plugins = [
                        {name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer', description: 'Portable Document Format'},
                        {name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai', description: ''},
                        {name: 'Native Client', filename: 'internal-nacl-plugin', description: ''}
                    ];
                    plugins.length = 3;
                    return plugins;
                }
            });

            // Fake languages
            Object.defineProperty(navigator, 'languages', {get: () => ['zh-CN', 'zh', 'en']});

            // Fake chrome object
            window.chrome = {
                runtime: {id: undefined, connect: function(){}, sendMessage: function(){}},
                loadTimes: function(){return {}},
                csi: function(){return {}},
                app: {isInstalled: false, InstallState: {INSTALLED: 'installed', NOT_INSTALLED: 'not_installed'}, RunningState: {CANNOT_RUN: 'cannot_run', READY_TO_RUN: 'ready_to_run', RUNNING: 'running'}},
            };

            // Override permissions
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) =>
                parameters.name === 'notifications'
                    ? Promise.resolve({ state: Notification.permission })
                    : originalQuery(parameters);

            // Fake screen properties
            Object.defineProperty(screen, 'colorDepth', {get: () => 24});

            // Override toString to hide modifications
            const originalToString = Function.prototype.toString;
            Function.prototype.toString = function() {
                if (this === navigator.permissions.query) {
                    return 'function query() { [native code] }';
                }
                return originalToString.call(this);
            };
            """
        )

        page = context.new_page()
        page.set_default_timeout(30000)

        try:
            yield browser, context, page
        finally:
            page.close()
            context.close()
            browser.close()
            logger.debug("Browser closed")


def save_browser_cookies(context: BrowserContext) -> None:
    """Save cookies from browser context to disk."""
    cookies = context.cookies()
    save_cookies(cookies)
