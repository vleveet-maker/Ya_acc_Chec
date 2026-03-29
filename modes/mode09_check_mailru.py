"""Check mail.ru accounts and save cookies."""

from time import time

from modes.common import setup_environment

setup_environment()

from check_mailru_accounts import check_mailru_accounts_main  # noqa: E402


def run() -> None:
    check_mailru_accounts_main()


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
