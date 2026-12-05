---
title: "ADR-0003: Deterministic extraction, no LLM"
status: "Accepted"
date: "2026-12-05"
authors: "David Mitchell"
tags: ["architecture", "decision", "extraction"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted

## Context

The sources are a mix of public JSON APIs and server-rendered HTML pages, with one source (deadlists) that loads data on the client. The collected facts are dates, venues, setlists, personnel, and identifiers. Phase 1 requires the same input to produce the same rows every time and requires every fact to trace to a source. An LLM reading a page can return different output on a second run and can state facts the page does not contain, which makes it hard to tell a source disagreement from an extraction error.

## Decision

We will extract only with APIs and deterministic parsers: JSON decoding, BeautifulSoup, lxml, and regular expressions. No LLM is called at any point in collection. When a page cannot be parsed deterministically, the source is dropped or the parser is fixed, not handed to a model.

## Consequences

### Positive

- **POS-001**: The same saved fixture always produces the same rows, so offline tests can assert exact output.
- **POS-002**: A conflict in the conflicts table reflects a real difference between sources, not a model's reading of one of them.
- **POS-003**: Collection needs no API key, no model cost, and no network call beyond the source itself.

### Negative

- **NEG-001**: Each source needs a hand-written parser, and a site redesign breaks it until someone fixes it.
- **NEG-002**: Messy free-text fields, such as notes and song title variants, are stored as found and not normalised in phase 1.

## Alternatives Considered

### LLM extraction from pages

- **ALT-001**: **Description**: Pass each page to a model and ask for structured data.
- **ALT-002**: **Rejection Reason**: Output is not repeatable, can include invented values, and costs money per page. It breaks the idempotence and provenance rules.

### LLM only as a fallback for unparsable pages

- **ALT-003**: **Description**: Use deterministic parsers first and a model when they fail.
- **ALT-004**: **Rejection Reason**: Any fallback path puts model output into the store and weakens the guarantee that every row is reproducible. A failing parser is a signal to fix it.

## Implementation Notes

- **IMP-001**: Each source gets a parser tested on saved fixtures, with no network access in tests.
- **IMP-002**: A parser that finds no data raises an error and loads nothing, so a layout change does not load empty or wrong rows.
- **IMP-003**: Success criterion: the repo has no model client dependency and no code path that calls one.

## References

- **REF-001**: `BACKLOG.md` Guiding Policy, rules section.
- **REF-002**: [ADR-0005](0005-never-overwrite-conflicts-table.md) relies on extraction errors being rare enough that a conflict means a real difference.
