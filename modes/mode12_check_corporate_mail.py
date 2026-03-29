"""Corporate Yandex mailbox check with proxy from proxy.txt."""

from time import time

from modes.common import setup_environment

setup_environment()

from check_corporate_yandex_mail import check_corporate_yandex_mail_main  # noqa: E402


def run() -> None:
    check_corporate_yandex_mail_main()


if __name__ == "__main__":
    start = time()
    run()
    print(f"Completed in {round(time() - start, 0)} sec")
