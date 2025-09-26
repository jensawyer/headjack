from __future__ import annotations

import json
import logging
import os
import sys
import uuid
from collections.abc import Iterable
from typing import Any

REDACT_KEYS = {"authorization", "token", "password", "secret"}


class RedactFilter(logging.Filter):
    def __init__(self, keys: Iterable[str] | None = None) -> None:
        super().__init__()
        self.keys = {k.lower() for k in (keys or REDACT_KEYS)}

    def filter(self, record: logging.LogRecord) -> bool:
        # Attach a redacted dict if `record.extra` is provided as dict.
        extra = getattr(record, "extra", None)
        if isinstance(extra, dict):
            record.extra = _redact(extra, self.keys)
        return True


def _redact(data: dict[str, Any], keys: set[str]) -> dict[str, Any]:
    def mask(v: Any) -> Any:
        if isinstance(v, str):
            return "[REDACTED]"
        return v

    out: dict[str, Any] = {}
    for k, v in data.items():
        out[k] = mask(v) if k.lower() in keys else v
    return out


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "time": self.formatTime(record, datefmt="%Y-%m-%dT%H:%M:%S"),
            "name": record.name,
            "message": record.getMessage(),
        }
        # Attach optional fields if present
        for attr in ("run_id", "command"):
            if hasattr(record, attr):
                payload[attr] = getattr(record, attr)
        extra = getattr(record, "extra", None)
        if isinstance(extra, dict):
            payload.update(extra)
        return json.dumps(payload, ensure_ascii=False)


def get_logger(
    name: str, *, fmt: str | None = None, level: str | None = None, run_id: str | None = None
) -> logging.LoggerAdapter[logging.Logger]:
    env_fmt = os.getenv("HEADJACK_LOG_FORMAT", "json") or "json"
    fmt = (fmt or env_fmt).lower()
    env_level = os.getenv("HEADJACK_LOG_LEVEL", "INFO") or "INFO"
    level_value: str = level if level is not None else env_level
    run_id = run_id or str(uuid.uuid4())

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level_value.upper(), logging.INFO))
    logger.propagate = False

    # Clear existing handlers in case of repeated setup
    logger.handlers.clear()

    handler = logging.StreamHandler(stream=sys.stdout)
    if fmt == "json":
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))

    handler.addFilter(RedactFilter())
    logger.addHandler(handler)

    # Attach constant attributes for convenience
    adapter: logging.LoggerAdapter[logging.Logger] = logging.LoggerAdapter(
        logger, {"run_id": run_id}
    )
    return adapter
