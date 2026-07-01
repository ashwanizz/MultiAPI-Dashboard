"""
Logging module for MultiAPI Dashboard.

Configures rotating file-based logging to logs/api.log with
console output for errors. All API calls, queries, and errors
are logged with timestamps.
"""

import logging
import os
from logging.handlers import RotatingFileHandler

from config import LOGS_DIR


def setup_logger(name: str = "multiapi") -> logging.Logger:
    """
    Set up and return a configured logger instance.

    Args:
        name: Logger name identifier.

    Returns:
        Configured logging.Logger instance.
    """
    logger = logging.getLogger(name)

    # Avoid duplicate handlers if called multiple times
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # ── File Handler (Rotating) ──────────────────────────────
    log_file = os.path.join(LOGS_DIR, "api.log")
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)

    file_format = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)-8s] [%(module)-12s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_format)

    # ── Console Handler (Errors only) ────────────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.ERROR)

    console_format = logging.Formatter(
        fmt="[%(levelname)s] %(message)s"
    )
    console_handler.setFormatter(console_format)

    # ── Attach Handlers ──────────────────────────────────────
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info("=" * 60)
    logger.info("MultiAPI Dashboard logger initialized")
    logger.info("=" * 60)

    return logger


# Global logger instance
logger = setup_logger()
