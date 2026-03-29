"""Save auto.ru cookies for mail.ru accounts."""

from time import time

from modes.common import setup_environment

setup_environment()

from check_mailru_accounts import check_mailru_accounts_autoru  # noqa: E402


def run() -> None:
    check_mailru_accounts_autoru()


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
