"""Change passwords for active Yandex accounts."""

from time import time

from modes.common import setup_environment

setup_environment()

from check_yandex_accounts import change_password_for_ok_accs_main  # noqa: E402


def run() -> None:
    change_password_for_ok_accs_main()


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
