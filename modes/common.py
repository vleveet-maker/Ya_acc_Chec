"""Shared bootstrap for mode-specific entrypoints."""

import logging
import sys
from pathlib import Path


def setup_environment() -> None:
    """Ensure project root is on sys.path and configure logging once."""
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    if not logging.getLogger().handlers:
        logging.basicConfig(
            handlers=[logging.StreamHandler()],
            level=logging.DEBUG,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        )
