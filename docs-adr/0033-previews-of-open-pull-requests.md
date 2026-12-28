---
title: "ADR-0033: Open pull requests are previewed in their own folder on the site"
status: "Proposed"
date: "2026-12-28"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed 2026-12-28 with W-0153. Amends ADR-0029: replaces its fixed work branch and what starts a deploy.

## Context

The owner reviews work on an iPhone before it is merged. ADR-0029 did that by putting one named branch on the live site in place of `main`. The usual practice is a separate preview per pull request while the live site stays on `main`. The owner pointed to `rossjrw/pr-preview-action` and asked for its subfolders and automatic cleanup, plus a "preview" page on the main site that lists the work in progress and is gone when there is none. No comments on pull requests.

That action needs Pages set to "Deploy from branch" and says it does not work with the "GitHub Actions" source this site uses. It would mean two settings to change and a branch of built pages in the repository. That branch would be small: git stores only files that differ, and measured with git on 2026-12-28 a copy identical to `main` added nothing and pull request 13's copy, with a page per show, added about 3.4 MB. It does not make a list of what is open, so the Preview page would still need our own code.

## Decision

1. The `Pages` workflow publishes `main` at the root and each open pull request in `preview/pr-<number>/`, in one deploy. `preview/index.html` lists them, and the menu of every page on the main site links to it. With no open pull request there is no page, folder or link.
2. Every run rebuilds the site from the pull requests open at that moment (`src/previews.py`). Nothing is stored between runs, so nothing has to be cleaned up.
3. What is built is the newest commit that passed CI, on `main` and on each pull request. `Pages` starts when a CI run finishes (`workflow_run`), so it always runs as `main`, which the `github-pages` environment allows.
4. Each site is built in its own job with a token that can only read. The publishing job runs no code of ours and is the only one that can deploy. A pull request that fails to build is reported on the Preview page and does not hold up the site.
5. `refresh-previews.yml` starts `Pages` when a pull request closes, and once a day.
6. Pull requests from forks are not previewed.

Rejected: the action above, because of the settings and because the Preview page needs our own code either way (the owner chose to keep this version, 2026-12-28); a label that puts one branch on the live site (built first, dropped before merge: one branch at a time, and it takes `main` off the site); another host such as Cloudflare Pages or Netlify (a second account and address for what one deploy can do).

## Consequences

- No repository setting changes.
- A preview appears or updates a few minutes after its checks pass. All builds run side by side, so more pull requests add little time.
- `main` is published after its CI run instead of running the checks a second time.
- Commits that start no checks, such as the `populate` data commits, are published after the `CI` workflow is run by hand on their branch.
- GitHub starts nothing for a pull request with merge conflicts. Its preview keeps the last commit that passed, and if it is closed in that state its preview stays until the next publish, at most about a day.
- The Pages limit of 1 GB for the whole site bounds how many previews fit.
- The workflow files always come from `main`, so a change to them does not show in a preview. Running `Pages` by hand from a branch tries that branch's version and stops before publishing.
