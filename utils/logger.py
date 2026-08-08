"""
utils/logger.py

Configures a single, app-wide logger. Every other module should
import get_logger() from here rather than creating its own
logging setup, so all log output ends up in one consistent place.
"""

import logging
from pathlib import Path

LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_FILE = LOG_DIR / "app.log"


def get_logger(name: str) -> logging.Logger:
    """
    Return a configured logger for the given module.

    Args:
        name: Typically __name__ from the calling module, so log
            messages show exactly which file they came from.

    Returns:
        A logging.Logger writing to both app.log and the console.
    """
    LOG_DIR.mkdir(exist_ok=True)

    logger = logging.getLogger(name)

    # Without this check, importing this function multiple times
    # (which happens constantly as different modules import each
    # other) would attach duplicate handlers, causing every log
    # message to be printed multiple times.
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger