---
title: "ADR-0024: A static site on GitHub Pages"
status: "Accepted"
date: "2026-12-11"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Accepted 2026-12-11 by the project owner, who asked for a user interface published on GitHub Pages, starting with the simplest thing that works.

## Context

Phase 1 stores data and has no interface. The owner wants to explore the data with charts and other views. The data is committed as CSV and JSON, so a site can read it directly with no server.

## Decision

1. The site is static files in `site/`, with no build step to begin with.
2. A `pages` workflow publishes `site/` with the official Pages actions. It runs on demand, and on a push to `main` that changes `site/`.
3. Pages is set to deploy from GitHub Actions. The owner switches that on once in the repository settings; the token a workflow holds cannot.
4. The site reads published data files and holds no copy of the data.

## Consequences

- Nothing to host or pay for; every change to the site is a commit.
- Deployments run from `main` only (the `github-pages` environment default), so the page appears after the first merge.
- Large data files will need a smaller extract for the browser. That is a later item.
