from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

_LOG_PATH = Path(__file__).resolve().parent / "speech.log"


def _get_logger() -> logging.Logger:
    logger = logging.getLogger("speech_summarizer")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    handler = RotatingFileHandler(
        _LOG_PATH, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def log_transcript(text: str, source: Optional[str] = None) -> None:
    cleaned = text.strip()
    if not cleaned:
        return
    logger = _get_logger()
    prefix = f"source={source} | " if source else ""
    logger.info("%s%s", prefix, cleaned)
