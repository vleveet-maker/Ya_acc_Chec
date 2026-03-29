"""Test launch with BrowserForge fingerprints (Playwright Chromium)."""

from time import time, sleep

from modes.common import setup_environment

setup_environment()

from browserforge.fingerprints import FingerprintGenerator  # noqa: E402
from browserforge.injectors.playwright import NewContext  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402


def run() -> None:
    fp = FingerprintGenerator().generate()
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=False, args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",
        ])
        context = NewContext(browser, fingerprint=fp)
        page = context.new_page()
        page.goto("https://www.wikipedia.org/")
        sleep(10)  # дать время визуально проверить
        browser.close()


if __name__ == "__main__":
    start = time()
    run()
    print(f"Completed in {round(time() - start, 0)} sec")
