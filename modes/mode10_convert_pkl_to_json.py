"""Convert .pkl cookie files to .json for a selected directory."""

from time import time

from modes.common import setup_environment

setup_environment()

from converter_pkl_to_json import convert_pkl_to_json_files_from_dir  # noqa: E402


def run() -> None:
    convert_pkl_to_json_files_from_dir()


if __name__ == '__main__':
    start = time()
    run()
    print(f'Completed in {round(time() - start, 0)} sec')
