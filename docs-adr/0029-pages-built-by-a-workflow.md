---
title: "ADR-0029: The Pages site is built and deployed by a workflow"
status: "Proposed"
date: "2026-12-18"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed 2026-12-18 for phase 2 (the owner asked for quick iterations of the Pages site). Accepted when the owner sets the Pages source to GitHub Actions. Changes decision 2 of ADR-0024; decisions 1 and 3 stand.

## Context

ADR-0024 deploys `docs/` from a branch with no build step. The views need small derived files (W-0059), because the stored exports are too large for a browser. W-0059 and ADR-0011 keep derived files out of git, so something must build them before the site is served. Pages was never switched on, so no deployment exists to migrate.

## Decision

1. The `Pages` workflow builds the view files with `python -m src.main site` and deploys `docs/` with GitHub's Pages actions, on every push to `main` and on demand.
2. Pages in the repository settings uses the source "GitHub Actions". The owner sets this once.
3. The built files go to `docs/data/`, which is gitignored.

## Consequences

- Every merge to `main` redeploys the site with data built from the exports on `main`.
- A work branch is not deployed; it is previewed locally or by publishing its built files elsewhere.
  Amended 2026-12-27 (W-0151): the workflow first runs the CI checks (lint, types, tests, site build) and deploys only if they pass. The phase 2 work branch also deploys, so the owner can review the live pages before merging, but only on a push while its pull request is open; after the merge only `main` deploys, and only `main` deploys on demand. If the pull request is closed without merging, the live site keeps the branch's pages until `main` next deploys (run the workflow on `main` on demand).
  Amended 2026-12-28 (W-0153): only `main` is the live site. Work branches are previewed in their own folder beside it, and a deploy starts when a CI run finishes instead of running the checks itself (ADR-0033). This replaces the fixed work branch, the pull request check and the deploy on push above.
- The deploy needs Python and the package, so the build depends on the same code the tests cover.
