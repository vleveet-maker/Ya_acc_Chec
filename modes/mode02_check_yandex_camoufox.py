"""Проверка Yandex-аккаунтов через Camoufox (Playwright Firefox)."""

from time import time

from modes.common import setup_environment

setup_environment()

from check_yandex_camoufox import check_yandex_accounts_camoufox_main  # noqa: E402


def run() -> None:
    check_yandex_accounts_camoufox_main()


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
