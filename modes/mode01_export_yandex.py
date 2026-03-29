"""Export Yandex accounts from combined.txt to combined.xlsx."""

from time import time

from modes.common import setup_environment

setup_environment()

from read_combined import read_combined_main  # noqa: E402


def run() -> None:
    read_combined_main(1)


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
