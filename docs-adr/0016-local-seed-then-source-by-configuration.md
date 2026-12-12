---
title: "ADR-0016: Seed from local data, then pull from the source; switch by configuration"
status: "Proposed"
date: "2026-12-06"
authors: "David Mitchell"
tags: ["architecture", "decision", "sources", "configuration"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed. Starts W-0040. The direction comes from the project owner.

## Context

`Claude-investigation/data/` holds pinned copies of third-party datasets covering 1965 to 1995. Our live adapters (jerrybase, archive_org, deadlists) cover one year at a time. The pipeline already has a conflict process: sources never overwrite each other, and disagreements are recorded with both values and both sources.

## Decision

1. Keep the local data where it is.
2. Each source has a reader that returns the same normalised dataset as today's adapters. A source can have two readers: `local` (files in the repo) and `remote` (the origin, fetched through `src/fetch.py`).
3. A config file (`config/sources.yaml`) names, per source, which reader to use and where it points. Changing a source from `local` to `remote` is a config change only. No pipeline code changes.
4. Two kinds of run use the same pipeline:
   - **Seed run:** read the local sources to fill the database once.
   - **Regular run:** read the remote sources to refresh, using the fetch-side dedupe in ADR-0015.
5. The existing conflict process handles disagreement between sources, local or remote. No new precedence rules are added by this ADR; precedence stays with W-0021.

## Consequences

- 1965 to 1995 can be seeded without scraping.
- The same source keeps one identity whether it is read locally or remotely, so a later remote run adds or corrects rows through the normal conflict process.
- Each reader has its own test on a saved fixture, offline.
- Open: which sources go first (gdshowsdb and deadlyarchive-data are the candidates) and the exact config keys.
