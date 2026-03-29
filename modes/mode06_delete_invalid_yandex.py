"""Delete invalid Yandex accounts from combined.xlsx."""

from time import time

from modes.common import setup_environment

setup_environment()

from check_yandex_accounts import delete_unvalid_accounts_from_xlsx  # noqa: E402


def run() -> None:
    delete_unvalid_accounts_from_xlsx()


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
