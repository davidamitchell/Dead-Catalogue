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

Decision 2 is changed by ADR-0029 (proposed 2026-12-18): a workflow builds and deploys the site.

Accepted 2026-12-11 by the project owner, who asked for a user interface published on GitHub Pages, starting with the simplest thing that works.

## Context

Phase 1 stores data and has no interface. The owner wants to explore the data with charts and other views. The data is committed as CSV and JSON, so a site can read it directly with no server.

## Decision

1. The site is static files in `docs/` (`docs/index.html`), with no build step to begin with. `docs/.nojekyll` stops Pages from running Jekyll over the reference documents that live beside it.
2. Pages is set to deploy from a branch and the `/docs` folder. The owner chooses the branch, so it can be a work branch or `main`; a push to that branch is the deployment, and no workflow is needed. The owner sets this once in the repository settings; the token a workflow holds cannot.
3. The site reads published data files and holds no copy of the data.

## Consequences

- Nothing to host or pay for, and no deploy workflow to maintain; every change to the site is a commit.
- Pages serves only `/` or `/docs`, so the site shares `docs/` with the reference documents, which are served as plain files.
- Large data files will need a smaller extract for the browser. That is a later item.
