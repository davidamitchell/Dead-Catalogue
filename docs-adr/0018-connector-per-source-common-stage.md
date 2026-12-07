---
title: "ADR-0018: Connector per source, then a common stage and upsert load"
status: "Accepted"
date: "2026-12-06"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted. The model comes from the project owner.

## Context

Sources differ in naming, numbering, identifiers and quirks. If those differences reach the shared code, every new source changes the core.

## Decision

1. Each source has a connector that fetches, checks, cleans and transforms its data into one normalised record shape.
2. All source-specific detail (identifiers, numbering, naming, what counts as a concert) stays inside its connector.
3. A common stage works only on normalised records: check, deduplicate, stage. It then loads by upsert.
4. Documentation follows the same boundary. `docs/architecture.md` describes the shape and gives each connector a brief summary. Each connector's details live on its own page in `docs/connectors/`.
5. Documentation contains no counts, sums or data values, and nothing else that depends on the data itself.

## Consequences

### Positive

- **POS-001**: A source is added without changing the common stage, the store or the exports.
- **POS-002**: Source quirks have one home, in code and in documentation.

### Negative

- **NEG-001**: The normalised record shape must express what every connector can claim, and changing it touches all connectors.

## Alternatives Considered

### Shared parsing with per-source flags

- **ALT-001**: **Description**: One parser configured by flags per source.
- **ALT-002**: **Rejection Reason**: Source differences reach the shared code.

## References

- **REF-001**: [`docs/architecture.md`](../docs/architecture.md), [ADR-0016](0016-local-seed-then-source-by-configuration.md), [ADR-0017](0017-universal-event-id-and-lookup-table.md).
