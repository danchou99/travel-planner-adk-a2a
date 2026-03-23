"""
utils/logger.py — Centralised logging configuration.

All modules should obtain their logger via:
    from src.utils.logger import get_logger
    logger = get_logger(__name__)
"""

import logging
import sys
from src.config.settings import settings

_FMT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FMT = "%Y-%m-%d %H:%M:%S"


def _configure_root_logger() -> None:
    """Configure the root logger once."""
    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format=_FMT,
        datefmt=_DATE_FMT,
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )


_configure_root_logger()


def get_logger(name: str) -> logging.Logger:
    """Return a named logger inheriting root configuration."""
    return logging.getLogger(name)
