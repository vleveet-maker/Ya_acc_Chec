"""Test launch with Camoufox (stealth Firefox)."""

from time import time, sleep

from modes.common import setup_environment

setup_environment()

from camoufox import Camoufox  # noqa: E402


def run() -> None:
    browser = Camoufox()
    fox = browser.start()  # playwright-like Browser
    page = fox.new_page()
    page.goto("https://www.wikipedia.org/")
    sleep(10)  # дать время визуально проверить
    fox.close()


if __name__ == "__main__":
    start = time()
    run()
    print(f"Completed in {round(time() - start, 0)} sec")
