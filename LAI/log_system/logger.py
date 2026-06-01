"""Shared logger factory."""

from __future__ import annotations

import logging


def get_logger(name: str) -> logging.Logger:
    """Return a process-wide configured logger."""
    logger = logging.getLogger(name)
    if not logging.getLogger().handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
        )
    return logger
