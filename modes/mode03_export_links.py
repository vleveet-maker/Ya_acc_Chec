"""Export auto.ru links from lnk.txt to lnk.xlsx."""

from time import time

from modes.common import setup_environment

setup_environment()

from read_links import read_links_main  # noqa: E402


def run() -> None:
    read_links_main()


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
