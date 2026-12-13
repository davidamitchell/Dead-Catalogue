"""Run log (ADR-0021): one JSON object per line, readable, with no secrets."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import httpx
import pytest

from src.fetch import ChallengeError, Fetcher, RobotsDisallowedError
from src.runlog import JsonFormatter, configure, event, redact

SECRET_URL = "https://user:hunter2@a.test/p?token=abc123&page=2"


def format_record(**kw: object) -> dict[str, object]:
    record = logging.LogRecord("x.y", logging.INFO, __file__, 1, str(kw.pop("msg", "m")), (), None)
    for key, value in kw.items():
        setattr(record, key, value)
    return json.loads(JsonFormatter(clock=lambda: 0.0).format(record))


def test_a_line_has_time_level_logger_event_and_fields() -> None:
    line = format_record(msg="throttle", event_fields={"wait": 2.5, "host": "a.test"})
    assert line == {
        "ts": "1970-01-01T00:00:00Z",
        "level": "INFO",
        "logger": "x.y",
        "event": "throttle",
        "wait": 2.5,
        "host": "a.test",
    }


def test_redact_removes_credentials_and_query_values() -> None:
    assert (
        redact(f"fetching {SECRET_URL} now") == "fetching https://a.test/p?token=***&page=*** now"
    )


def test_redaction_covers_messages_fields_and_exception_text() -> None:
    try:
        raise ValueError(f"bad {SECRET_URL}")
    except ValueError as exc:
        record = logging.LogRecord("x", logging.ERROR, __file__, 1, f"m {SECRET_URL}", (), None)
        record.event_fields = {"url": SECRET_URL}
        record.exc_info = (type(exc), exc, exc.__traceback__)
    text = JsonFormatter().format(record)
    assert "hunter2" not in text and "abc123" not in text
    assert json.loads(text)["url"] == "https://a.test/p?token=***&page=***"


def test_configure_writes_json_lines_to_stdout_and_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "run.jsonl"
    configure(path)
    try:
        event(logging.getLogger("t"), "hello", n=1)
    finally:
        logging.getLogger().handlers.clear()
    out = capsys.readouterr().out.strip().splitlines()
    saved = path.read_text(encoding="utf-8").strip().splitlines()
    assert [json.loads(x)["event"] for x in out] == ["hello"]
    assert saved == out


# --- the fetch client names what it does ---------------------------------

ROBOTS_OK = httpx.Response(404)
UA = "test-bot/1.0 (+mailto:test@example.com)"


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


def fetcher(tmp_path: Path, handler) -> Fetcher:
    clock = Clock()
    client = httpx.Client(transport=httpx.MockTransport(handler), headers={"user-agent": UA})
    return Fetcher(
        client,
        tmp_path / "cache",
        sleep=clock.sleep,
        clock=clock.time,
        wall=clock.time,
        rng=lambda: 1.0,
    )


def events(caplog: pytest.LogCaptureFixture) -> list[tuple[str, dict[str, object]]]:
    return [
        (r.getMessage(), getattr(r, "event_fields", {}))
        for r in caplog.records
        if hasattr(r, "event_fields")
    ]


def test_a_request_and_then_a_cache_hit_are_logged(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    f = fetcher(
        tmp_path,
        lambda r: ROBOTS_OK if r.url.path == "/robots.txt" else httpx.Response(200, text="x"),
    )
    with caplog.at_level("INFO"):
        f.get(SECRET_URL.replace("user:hunter2@", ""))
        f.get(SECRET_URL.replace("user:hunter2@", ""))
    names = [name for name, _ in events(caplog)]
    assert names.count("request") == 2  # robots.txt and the page
    assert names.count("cache_hit") == 1
    assert any(
        fields.get("status") == 200 and fields.get("host") == "https://a.test"
        for _, fields in events(caplog)
    )


def test_a_throttle_says_how_long_and_what_set_it(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    calls = {"n": 0}

    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return ROBOTS_OK
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(429, headers={"Retry-After": "11"})
        return httpx.Response(200, text="x")

    with caplog.at_level("INFO"):
        fetcher(tmp_path, handler).get("https://a.test/p")
    throttles = [f for name, f in events(caplog) if name == "throttle"]
    assert len(throttles) == 1
    assert throttles[0]["host"] == "https://a.test"
    assert throttles[0]["status"] == 429
    assert 11 <= float(throttles[0]["wait"]) <= 12.2  # type: ignore[arg-type]
    assert throttles[0]["why"] == "server asked"


def test_a_robots_refusal_and_a_challenge_are_logged(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    def handler(r: httpx.Request) -> httpx.Response:
        if r.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow: /private/\n")
        return httpx.Response(
            200,
            text='<html><div class="cf-turnstile"></div></html>',
            headers={"content-type": "text/html"},
        )

    f = fetcher(tmp_path, handler)
    with caplog.at_level("INFO"):
        with pytest.raises(RobotsDisallowedError):
            f.get("https://a.test/private/x")
        with pytest.raises(ChallengeError):
            f.get("https://a.test/p")
    names = [name for name, _ in events(caplog)]
    assert "robots_refused" in names and "challenge" in names


def test_a_failed_run_exits_non_zero_and_its_last_line_says_why(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "populate", Path(__file__).parent.parent / "scripts" / "populate.py"
    )
    assert spec and spec.loader
    populate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(populate)
    monkeypatch.setattr(populate, "OUT", tmp_path / "out")
    try:
        code = populate.run(["not-a-year"])
    finally:
        logging.getLogger().handlers.clear()
    last = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert code == 1
    assert last["event"] == "failed" and "ValueError" in last["reason"]
    assert (
        (tmp_path / "out" / "run.jsonl")
        .read_text(encoding="utf-8")
        .strip()
        .endswith(json.dumps(last, ensure_ascii=False))
    )


def test_a_programming_error_in_a_run_logs_its_traceback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "populate", Path(__file__).parent.parent / "scripts" / "populate.py"
    )
    assert spec and spec.loader
    populate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(populate)
    monkeypatch.setattr(populate, "OUT", tmp_path / "out")

    def broken(*_args: object, **_kwargs: object) -> int:
        raise KeyError("typo")

    monkeypatch.setattr(populate, "populate", broken)
    try:
        code = populate.run(["1977"])
    finally:
        logging.getLogger().handlers.clear()
    lines = [json.loads(x) for x in capsys.readouterr().out.strip().splitlines()]
    assert code == 1
    assert any(
        "Traceback" in line.get("error", "") and "KeyError" in line["error"] for line in lines
    )
    assert lines[-1]["event"] == "failed"
