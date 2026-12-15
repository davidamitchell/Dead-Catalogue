---
title: "ADR-0020: Precedence as YAML configuration and a resolved view"
status: "Accepted"
date: "2026-12-07"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted. (Amended 2026-12-15 by ADR-0028: the `setlist` entry also picks the shown setlist variant.) Implements the precedence rule in the Guiding Policy and assumption A6 (YAML).

## Context

Sources disagree on single-valued event fields (ADR-0005, ADR-0009). The query code held a fixed source order, so changing which source to trust meant editing code.

## Decision

1. `config/precedence.yaml` maps each field to source ids, most trusted first. A source not listed ranks below listed ones.
2. `src/precedence.py` builds a resolved view from stored facts on demand: one row per event and single-valued field, with value, source and status. Nothing is written, so a changed rule takes effect without reloading.
3. Sources that agree resolve without a rule. If they disagree and no listed source holds a value, the field is `unresolved: no rule`. If the top-ranked source gives several values, it is unresolved too. The first source never wins by default.
4. Stored facts and conflicts are never changed by precedence.
5. The per-decade queries read the `setlist` entry of the same file for which source's setlist to use.
6. Each rule should cite a witnessed conflict or the source's known strength (`docs/sources.md`).

## Consequences

- Source names leave the query code; the rules are reviewable data.
- Recording-level fields, whole-setlist resolution and current-version handling are not covered (W-0022).
- The list of single-valued fields is still in `src/db.py`. (Amended 2026-12-14: `src/db.py` was split (W-0072); the list is now in `src/precedence.py`, beside the rules it will join in YAML.)
