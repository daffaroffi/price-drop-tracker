"""Structured logging configuration for the price tracker backend.

Logs are emitted as JSON lines when ``LOG_FORMAT=json`` so they can be
consumed by log aggregators (Loki, ELK, CloudWatch). Plain text is used by
default for local development.
"""
from __future__ import annotations

import json
import logging
import os
import sys
from typing import Any

_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


class JsonFormatter(logging.Formatter):
    """Minimal JSON lines formatter for structured logs."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        extra = getattr(record, "extra_fields", None)
        if isinstance(extra, dict):
            payload.update(extra)
        return json.dumps(payload, ensure_ascii=False)


def get_log_level() -> int:
    """Resolve the log level from the environment."""
    return _LEVELS.get(os.getenv("LOG_LEVEL", "INFO").upper(), logging.INFO)


def configure_logging() -> None:
    """Configure the root logger once per process."""
    root = logging.getLogger()
    if root.handlers:
        return  # already configured (e.g. by uvicorn in production)

    fmt = os.getenv("LOG_FORMAT", "text")
    if fmt == "json":
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
    else:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
            )
        )
    handler.setLevel(get_log_level())
    root.addHandler(handler)
    root.setLevel(get_log_level())
    # Keep uvicorn's access log readable but lower noisy third-party logs.
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)
