---
title: "ADR-0013: BeautifulSoup for HTML parsing"
status: "Accepted"
date: "2026-12-06"
authors: "David Mitchell"
tags: ["architecture", "decision", "dependencies"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted. Needed by the jerrybase adapter (W-0006, W-0007).

## Context

The project rules require deterministic extraction (ADR-0003). jerrybase, jerrygarcia and deadlists return HTML. Setlist spans, segue marks and tables are nested and carry stray whitespace, so regular expressions would break on small layout changes.

## Decision

Use `beautifulsoup4` with the standard library `html.parser` backend. It adds one dependency (plus `soupsieve`) and no compiled extension, so the devcontainer and Actions installs stay simple. `lxml` is not added; it can be swapped in later if a page is too large or malformed for `html.parser`.

## Consequences

### Positive

- Parsers select by structure (`#musicians-content`, `span.text-nowrap`), not by text position.
- Tests parse saved fixtures offline.

### Negative

- `html.parser` is slower than `lxml`. The full load is about 2,300 pages at one request per 1.5 seconds, so the network dominates; W-0026 measures it.

## Alternatives Considered

- **Regular expressions only**: rejected as fragile.
- **lxml**: faster, but needs a compiled wheel; not needed yet.
- **Standard library `html.parser` directly**: no dependency, but each parser would need its own tree handling.

## References

- ADR-0003, `src/sources/jerrybase.py`
