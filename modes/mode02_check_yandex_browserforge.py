"""Проверка Yandex-аккаунтов через BrowserForge (Playwright Chromium)."""

from time import time

from modes.common import setup_environment

setup_environment()

from check_yandex_browserforge import check_yandex_accounts_browserforge_main  # noqa: E402


def run() -> None:
    check_yandex_accounts_browserforge_main()


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
