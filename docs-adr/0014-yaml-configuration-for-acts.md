---
title: "ADR-0014: YAML configuration for acts, with PyYAML"
status: "Accepted"
date: "2026-12-06"
authors: "David Mitchell"
tags: ["architecture", "decision", "configuration", "dependencies"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted. Starts W-0021 and W-0029; the format was chosen by the project owner (assumption A6).

## Context

The project must collect more bands later (Dead & Company, side projects) without code changes. A year list from jerrybase mixes the Grateful Dead with other bands, and it includes private and cancelled events.

## Decision

1. `config/acts.yaml` lists the acts to collect. Each entry has `act_id`, `name`, and the way jerrybase names the act (`band`, `act_type`). `include_categories` says which jerrybase categories count as shows (default `Public`).
2. `src/config.py` loads it with `yaml.safe_load` and rejects a missing list, a bad entry or a duplicate `act_id`.
3. The loader adds `PyYAML` as a dependency (`types-PyYAML` for mypy in dev).
4. Precedence rules and the single-valued field list will join this file in W-0021.

## Consequences

- Adding a band is a YAML edit. A row whose band is not listed is out of scope by configuration; it is not reported as skipped.
- Cancelled, private and day-less rows for a listed band are returned as skipped, with a reason, so nothing disappears silently.

## Alternatives Considered

- **Constants in code**: rejected; the owner asked for config-only band changes.
- **JSON or TOML**: the owner chose YAML.

## References

- ADR-0011, `config/acts.yaml`, `src/config.py`

## Amendment (2026-12-13): selection fields moved out of `config/acts.yaml`

Decision 1 no longer describes the file. `config/acts.yaml` holds only `act_id` and `name`. The way jerrybase names an act (`band`, `act_type`) and `include_categories` are that source's `options` in `config/sources.yaml`; see the amendment to [ADR-0019](0019-connector-port-and-registry.md). Adding a band is now an act entry here plus an entry in that source's options, and the source's factory rejects an `act_id` this file does not hold.
