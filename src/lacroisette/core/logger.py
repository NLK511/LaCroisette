"""Structured logging setup."""

from __future__ import annotations

import json
import logging
import time


class JsonFormatter(logging.Formatter):
    """Small JSON formatter for deterministic structured logs."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": int(time.time() * 1000),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        return json.dumps(payload, sort_keys=True)


def get_logger(name: str, level: str = "INFO") -> logging.Logger:
    """Return logger configured with JSON logs and no duplicate handlers."""

    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)

    logger.propagate = False
    return logger
