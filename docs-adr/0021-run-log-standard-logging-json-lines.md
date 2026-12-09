---
title: "ADR-0021: Run log with standard logging and JSON lines; the run ledger of ADR-0011 stays"
status: "Proposed"
date: "2026-12-08"
authors: "David Mitchell"
tags: ["architecture", "decision", "logging"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed, amended after a sub-agent review the same day. The owner asked for the convention to be found, not assumed; the evidence is below and the choices follow it. Accept or change before W-0023 is built.

## Context

Condition 7 needs every run to be observable: what was fetched, what was refused, what was slowed, what changed. Today the fetch client and scripts log through `logging` with no format, and nothing is stored. The `runs` table exists and the loader accepts run rows, but `scripts/populate.py` supplies none. ADR-0011 (item 6) and ADR-0012 (item 5) already decided a committed run ledger, one row per run, so the same run id on the same inputs gives identical exports. This ADR builds on that and does not replace it.

Evidence gathered (research sub-agent, 2026-12-08; the agent could not open some pages directly and relied on search snippets for the Python docs and OWASP, and the run-summary practice has no authoritative source):

- The Python logging docs call a module-level `logging.getLogger(__name__)` the idiomatic usage and configure handlers once in the entry point. The HOWTO says library code adds no handler other than `NullHandler` ([logging](https://docs.python.org/3/library/logging.html), [HOWTO](https://docs.python.org/3/howto/logging.html)).
- structlog, python-json-logger and ECS formatters all plug into the standard library; none replaces it ([structlog](https://www.structlog.org/en/25.5.0/standard-library.html), [python-json-logger](https://github.com/nhairs/python-json-logger/blob/main/README.md)).
- 12-factor: the process writes its event stream to stdout and does not manage log files ([12factor.net/logs](https://12factor.net/logs)). In GitHub Actions, stdout is the run log.
- No schema is mandated. OpenTelemetry and ECS define field names, but a small batch job is free to use a flat set ([OpenTelemetry log data model](https://opentelemetry.io/docs/specs/otel/logs/data-model/)).
- Artifacts and logs are kept 90 days by default; the repository setting allows 1 to 90 days for public repositories and 1 to 400 for private ones ([GitHub docs](https://docs.github.com/en/organizations/managing-organization-settings/configuring-the-retention-period-for-github-actions-artifacts-and-logs-in-your-organization)). `upload-artifact` takes `retention-days` ([action.yml](https://github.com/actions/upload-artifact/blob/main/action.yml)).
- `::add-mask::` hides a registered value in the run log; redaction is not guaranteed for transformed values ([workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)).
- OWASP's logging guidance excludes passwords, access tokens, session identifiers, and URL credentials and sensitive query values ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)).
- Nothing found recommends committing logs to git.

Project constraints: re-running gives the same rows and the same exports (so a timestamped row must not land in `data/`; BACKLOG slice 5 already keeps the run log apart from that comparison); new dependencies need an ADR; `remote-client-etiquette` asks for every throttling event to be logged.

## Decision

1. **Standard library `logging` only.** Every module uses `logging.getLogger(__name__)` and never adds handlers. Handlers are configured once, in each script's entry point, through one function in `src/runlog.py`. No new dependency.
2. **JSON lines to stdout and to `build/<script>/run.jsonl`.** One object per event with fixed keys `ts` (UTC, ISO 8601), `level`, `logger`, `event` (a short stable name such as `throttle`, `cache_hit`, `robots_refused`, `challenge`, `request`), `run_id`, and event-specific fields as plain keys. Field names are our own flat set; no OpenTelemetry or ECS mapping.
3. **Events carry the facts; summary counts are derived.** The fetch client emits one event per request, cache hit, throttle, robots refusal and challenge refusal. A counting handler tallies events by name for the summary. The fetcher keeps its operational counters (`_requests`, `_retries`), because they enforce the retry budget; network policy must not depend on logging, and a test runs the retry budget with logging disabled. A throttle event has a scheduled wait, the wait actually slept, a nullable `status` (pacing after a success and robots delays have none), and a `signal` naming the header or rule that set the wait (`Retry-After`, rate-limit headers, robots crawl-delay, the host floor, backoff). A wait refused for exceeding the cap is its own event.
4. **Two records, split by whether they may differ between runs.**
   - **Run ledger row** (the existing `runs` table, committed per ADR-0011): `run_id`, start, end, status, and a short note. It is written by the populate script. The run id is supplied by the caller, so a re-run on the same inputs with the same id gives identical exports; the clock is injected in tests.
   - **`summary.json`** (artifact only): the ledger fields plus counts by event name, rows added per table, conflicts found, and one entry per source. "Rows added" is the difference between table counts before and after the load, computed by the script, because `load_dataset` returns totals. Also appended as Markdown to `$GITHUB_STEP_SUMMARY`.
5. **Logs are artifacts, kept apart from the cache.** The workflow uploads only the log and summary paths (`build/<script>/run.jsonl`, `summary.json`), not the fetch cache, which holds raw URLs, headers and bodies. It sets `retention-days: 90`, the requested retention, which repository settings can cap. Logs are not committed. When an artifact expires the ledger row and the data remain. A local run writes to a per-run directory so two runs in one checkout never share a file.
6. **Nothing secret is logged.** Sanitising applies to every output path: log messages, exception text, third-party records and untrusted header values, not only URLs. URLs lose userinfo and have query values replaced by `***`. Headers are never logged except the named rate-limit and `Retry-After` values, and those are logged as parsed numbers, not raw text. No connector reads a secret today; if one does, its value is registered with `::add-mask::` first. Tests drive the real failure paths (malformed `Retry-After`, a failed request with a credentialed URL, an exception message) and assert neither the credential nor the token appears in the log or the summary.
7. **Lifecycle and exit status.** The script wraps argument parsing, setup, the run, the re-run check and the export in one top-level `try`/`finally`, so a setup failure or a failed re-run check still writes a summary with a non-zero status. A hard kill or lost runner cannot write one; that case is out of scope and shows in the Actions run status.
8. **Stdout is JSON lines.** The existing plain `print` lines in `populate.py` become events; a test asserts every stdout line parses as JSON.

## Consequences

### Positive

- **POS-001**: Follows the documented standard-library pattern; the fetch client already uses it, so there is little to change.
- **POS-002**: One event stream answers what was fetched, refused and throttled, and the summary is derived from it.
- **POS-003**: Exports stay identical on re-run (the ledger row is deterministic for a given run id); logging cannot change network policy or the exports.
- **POS-004**: No new dependency.

### Negative

- **NEG-001**: A small JSON formatter is our own code to maintain (about twenty lines); `python-json-logger` would replace it.
- **NEG-002**: After the retention period (or a lower repository cap) a run's log and summary are gone. The ledger row and the data remain, but the counts do not.
- **NEG-003**: The ledger row is thin. A richer committed per-run record would need its own decision.

## Alternatives Considered

- **ALT-001**: `structlog`. Useful for bound context, but still needs a standard-library bridge for third-party records and adds a dependency for a small gain. Rejected for now.
- **ALT-002**: `python-json-logger`. A reasonable drop-in for the formatter; rejected only to avoid a dependency for twenty lines. Revisit if the formatter grows.
- **ALT-003**: `loguru`. Not the mainstream recommendation for code that other modules log into; not verified further. Rejected.
- **ALT-004**: OpenTelemetry. Built for services with a collector; no evidence a single-run batch job needs it. Rejected.
- **ALT-005**: Commit logs, or counts in the run row. Counts and timestamps differ per run and grow history; a leaked value would stay in git. The thin ledger row of ADR-0011 is kept and nothing more. Rejected.
- **ALT-007**: Leave the ledger unused and ignore ADR-0011. Rejected: W-0022 depends on it to answer a fact's state at any run.
- **ALT-006**: Plain text logs. Readable in the Actions UI but not queryable; JSON lines cost almost nothing more. Rejected.

## Implementation Notes

- **IMP-001**: `src/runlog.py`: `configure(run_id, path)`, a JSON formatter, a counting handler, a URL redactor. Tests use `caplog`-style handlers and the clock injected as elsewhere.
- **IMP-002**: The fetch client replaces its free-text warnings with named events carrying fields.
- **IMP-003**: Scripts call `configure` once and write the summary in a `finally` block.

## References

- **REF-001**: ADR-0010 (server signals), ADR-0011 (state in committed exports), ADR-0012 (the `runs` table).
- **REF-002**: BACKLOG W-0023, W-0024.
