"""Run log (ADR-0021): one JSON object per line on stdout and in a file, with no secrets.

Modules log through `logging.getLogger(__name__)` and call `event` for the facts a
reader wants. Only a script's entry point calls `configure`.
"""

from __future__ import annotations

import json
import logging
import re
import sys
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlsplit, urlunsplit

URL = re.compile(r"https?://[^\s\"'<>]+")


def _clean_url(match: re.Match[str]) -> str:
    parts = urlsplit(match.group(0))
    host = parts.netloc.rpartition("@")[2]
    query = "&".join(f"{key}=***" for key, _ in parse_qsl(parts.query, keep_blank_values=True))
    return urlunsplit((parts.scheme, host, parts.path, query, ""))


def redact(text: str) -> str:
    """Remove URL credentials and replace query values, so a token never reaches the log."""
    return URL.sub(_clean_url, text)


def event(logger: logging.Logger, name: str, level: int = logging.INFO, **fields: Any) -> None:
    """Log one named event with its fields."""
    logger.log(level, name, extra={"event_fields": fields})


class JsonFormatter(logging.Formatter):
    """One JSON line per record. The time is when the event was logged, so every handler
    writes the same time for it; `clock` replaces that only in tests."""

    def __init__(self, clock: Callable[[], float] | None = None) -> None:
        super().__init__()
        self._clock = clock

    def format(self, record: logging.LogRecord) -> str:
        when = self._clock() if self._clock else record.created
        line: dict[str, Any] = {
            "ts": datetime.fromtimestamp(when, UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "level": record.levelname,
            "logger": record.name,
            "event": record.getMessage(),
        }
        line.update(getattr(record, "event_fields", {}))
        if record.exc_info:
            line["error"] = self.formatException(record.exc_info)
        return redact(json.dumps(_plain(line), ensure_ascii=False, default=str))


def _plain(value: Any) -> Any:
    """Redact the strings first so an escaped URL in the JSON text cannot slip past."""
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, list | tuple | set):
        return [_plain(v) for v in value]
    return value


def configure(path: Path | None = None, level: int = logging.INFO) -> None:
    """Send every log line to stdout, and to `path` when given. Call once, from a script."""
    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(level)
    # httpx logs every request at INFO; the fetch client's own events replace that line
    logging.getLogger("httpx").setLevel(logging.WARNING)
    formatter = JsonFormatter()
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(path, mode="w", encoding="utf-8"))
    for handler in handlers:
        handler.setFormatter(formatter)
        root.addHandler(handler)
