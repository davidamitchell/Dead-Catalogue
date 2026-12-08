---
title: "ADR-0021: Run log with standard logging, JSON lines, and a run summary kept out of the data"
status: "Proposed"
date: "2026-12-08"
authors: "David Mitchell"
tags: ["architecture", "decision", "logging"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed. The owner asked for the convention to be found, not assumed; the evidence is below and the choices follow it. Accept or change before W-0023 is built.

## Context

Condition 7 needs every run to be observable: what was fetched, what was refused, what was slowed, what changed. Today the fetch client and scripts log through `logging` with no format, and nothing is stored. The `runs` table exists and nothing writes to it.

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
3. **Events carry the facts; counts are derived.** The fetch client emits one event per request, cache hit, throttle (with `status`, `wait_seconds`, and `signal` naming the header or rule that set the wait), robots refusal and challenge refusal. A counting handler tallies events by name. There is one source of truth; the fetcher keeps no second set of counters.
4. **Run summary is a JSON file, not a row in `data/`.** At the end of a run, and on failure, write `build/<script>/summary.json`: `run_id`, `started_at`, `finished_at`, `status`, counts by event name, rows added, conflicts found, and the source. Also append it as Markdown to `$GITHUB_STEP_SUMMARY`. The `runs` table is not written, because a timestamped row in the exports would make every re-run differ. Whether to keep or drop that table is left to a later decision.
5. **Logs are artifacts only.** The workflow uploads `build/` with an explicit `retention-days: 90` and `if: always()`. Logs are not committed. When an artifact expires, the committed data and the weekly PR remain; the log is not part of the record of the data.
6. **Nothing secret is logged.** URLs are logged with userinfo removed and query values replaced by `***`; request and response headers are never logged except the named rate-limit and `Retry-After` values. No secret is read by any current connector; if one is added, its value is registered with `::add-mask::` first. A test feeds a URL carrying credentials and a token and asserts neither appears in the log.
7. **Exit status** is the process exit code (non-zero on failure) and is repeated in `summary.json`.

## Consequences

### Positive

- **POS-001**: Follows the documented standard-library pattern; the fetch client already uses it, so there is little to change.
- **POS-002**: One event stream answers what was fetched, refused and throttled, and the summary is derived from it.
- **POS-003**: Exports stay identical on re-run; logging cannot break idempotency.
- **POS-004**: No new dependency.

### Negative

- **NEG-001**: A small JSON formatter is our own code to maintain (about twenty lines); `python-json-logger` would replace it.
- **NEG-002**: After 90 days a run's log is gone. Only the committed data outlives it.
- **NEG-003**: The `runs` table stays empty and unused for now.

## Alternatives Considered

- **ALT-001**: `structlog`. Useful for bound context, but still needs a standard-library bridge for third-party records and adds a dependency for a small gain. Rejected for now.
- **ALT-002**: `python-json-logger`. A reasonable drop-in for the formatter; rejected only to avoid a dependency for twenty lines. Revisit if the formatter grows.
- **ALT-003**: `loguru`. Not the mainstream recommendation for code that other modules log into; not verified further. Rejected.
- **ALT-004**: OpenTelemetry. Built for services with a collector; no evidence a single-run batch job needs it. Rejected.
- **ALT-005**: Commit logs or the run row to `data/`. Breaks same-rows-same-exports, grows history, and risks leaking a value permanently. Rejected.
- **ALT-006**: Plain text logs. Readable in the Actions UI but not queryable; JSON lines cost almost nothing more. Rejected.

## Implementation Notes

- **IMP-001**: `src/runlog.py`: `configure(run_id, path)`, a JSON formatter, a counting handler, a URL redactor. Tests use `caplog`-style handlers and the clock injected as elsewhere.
- **IMP-002**: The fetch client replaces its free-text warnings with named events carrying fields.
- **IMP-003**: Scripts call `configure` once and write the summary in a `finally` block.

## References

- **REF-001**: ADR-0010 (server signals), ADR-0011 (state in committed exports), ADR-0012 (the `runs` table).
- **REF-002**: BACKLOG W-0023, W-0024.
