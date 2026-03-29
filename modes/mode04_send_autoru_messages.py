"""Send messages on auto.ru using stored cookies."""

from time import time

from modes.common import setup_environment

setup_environment()

from autoru_send_messages import send_messages_main  # noqa: E402


def run() -> None:
    send_messages_main()


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
