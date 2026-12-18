---
title: "ADR-0015: Fetch-side dedupe decided from stored data, with a rolling recheck"
status: "Accepted"
date: "2026-12-06"
authors: "David Mitchell"
tags: ["architecture", "decision", "fetch"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted. Implements W-0039.

Amended in part by [ADR-0027](0027-shows-only-recordings-removed.md) on 2026-12-14: the archive.org rule and the refetch of a page whose date has a new recording are gone; a stored page is fetched again only when the rolling recheck makes it due.

## Context

No source sends ETag or Last-Modified on the pages used, and jerrybase and deadlists have no sitemap (spike run 47606543532). A persisted HTTP cache would never get a 304, so it saves nothing.

## Decision

The pipeline decides from its own stored data whether a request is needed.

- archive.org: one year search; item metadata is skipped for recordings already stored.
- jerrybase event pages and deadlists show pages: skipped when the show is stored with a setlist, unless it is due on a stateless rolling recheck (`recheck_weeks`, default 8, hash of key plus week number) or its date has a recording new to the database.
- `Fetcher(reuse_for)` stops repeat URLs within one run.

## Consequences

- Live proof (run 47608426161): requests fell from 475/73/62 to 2/12/12 with `data/` byte-identical.
- A change to a stored page can surface up to `recheck_weeks` weeks late.
- No ledger state is needed; a fresh runner behaves the same. A fetch ledger is deferred.
