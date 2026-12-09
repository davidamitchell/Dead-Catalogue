---
title: "ADR-0021: Run log with standard logging and JSON lines; the run ledger of ADR-0011 stays"
status: "Accepted"
date: "2026-12-08"
authors: "David Mitchell"
tags: ["architecture", "decision", "logging"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted 2026-12-09 by the project owner ("Yes and build"). Earlier: proposed, simplified at the owner's direction on 2026-12-09 (\"doesn't need overkill\") after a sub-agent review. The owner asked for the convention to be found, not assumed; the evidence is below and the choices follow it. Accept or change before W-0023 is built.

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

Keep it small. The log exists so a person can read a run and see what was fetched, throttled, refused and changed.

1. **Standard library `logging`, nothing added.** Modules use `logging.getLogger(__name__)`. Handlers are set once, in each script's entry point.
2. **One JSON object per line, to stdout.** The Actions run log is the log. Keys: `ts`, `level`, `logger`, `event`, and the event's own fields. Plain `print` lines in `populate.py` become log lines. The same lines are written to `build/<script>/run.jsonl`.
3. **The fetch client logs one named event per request, cache hit, throttle, robots refusal and challenge.** A throttle line says the wait and what set it (`Retry-After`, a rate-limit header, robots delay, the host floor, backoff). Existing counters that enforce the retry budget stay as they are; logging never affects network policy.
4. **No summary file and no counting handler.** To count, read the log (`jq` over the artifact). The existing `runs` table gets one row per run as ADR-0011 says (run id, start, end, status, note), so exports stay identical for the same run id.
5. **Upload the log as an artifact** with `retention-days: 90` and `if: always()`. Do not upload the fetch cache. Logs are not committed.
6. **No secrets in the log.** URLs are logged without userinfo and with query values replaced by `***`. Headers are not logged except the parsed rate-limit and `Retry-After` numbers. One test logs a credentialed URL through a failing request and asserts it does not appear.
7. **A failed run exits non-zero** and its last log line says why.

## Consequences

### Positive

- **POS-001**: Standard library only, no new dependency.
- **POS-002**: Plain lines a person or `jq` can read; nothing extra to maintain.
- **POS-003**: Exports are unaffected by logging.

### Negative

- **NEG-001**: After the retention period (or a lower repository cap) the log is gone; only the ledger row and the data remain.
- **NEG-002**: No ready-made counts; a reader counts events from the log.

## Alternatives Considered

- **ALT-001**: `structlog`, `python-json-logger`, `loguru`, OpenTelemetry. More than a small batch job needs; each adds a dependency or a collector. Rejected.
- **ALT-002**: A `summary.json` and counting handler. More code than the need justifies; `jq` answers the same questions. Rejected; can be added later if reading logs proves slow.
- **ALT-003**: Committing logs or counts. They differ every run and would break same-exports. Rejected.

## References

- **REF-001**: ADR-0010, ADR-0011 (run ledger), ADR-0012.
- **REF-002**: BACKLOG W-0023, W-0024.
- **REF-003**: Python logging [docs](https://docs.python.org/3/library/logging.html) and [HOWTO](https://docs.python.org/3/howto/logging.html); [12-factor logs](https://12factor.net/logs); GitHub [artifact retention](https://docs.github.com/en/organizations/managing-organization-settings/configuring-the-retention-period-for-github-actions-artifacts-and-logs-in-your-organization).
