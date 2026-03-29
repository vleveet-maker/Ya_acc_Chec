"""Obtain Yandex app passwords for successful accounts."""

from time import time

from modes.common import setup_environment

setup_environment()

from check_yandex_accounts import set_password_app_main  # noqa: E402


def run() -> None:
    set_password_app_main()


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
