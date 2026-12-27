---
title: "ADR-0033: A label on a pull request chooses what the live site shows"
status: "Proposed"
date: "2026-12-28"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed 2026-12-28 with W-0153. Amends ADR-0029: replaces its fixed work branch.

## Context

There is one Pages site, so it shows either `main` or one development branch. The owner reviews pages on an iPhone and wants to "easily switch to publishing from a development branch". ADR-0029 named one work branch in the workflow, so each new branch would need a workflow change. The choice has to last across pushes to the branch, survive merges to `main`, and end when the branch is merged.

GitHub limits how a workflow can do this. The `github-pages` environment allows deployments by branch, and a `pull_request` run counts as `refs/pull/N/merge`. `pull_request_target` runs as `main` but is blocked by default in public repositories since 2026-12-02.

## Decision

1. The site shows the open pull request labelled `live`, or `main` when there is none.
2. The `Pages` workflow deploys only when it runs on `main`. At the start of each run it reads the labels (`src/live_ref.py`), then checks, builds and deploys the chosen commit. It never relies on what started it.
3. `live-label.yml` starts the `Pages` workflow on `main` when the label is added or removed, or when a labelled pull request is pushed to, closed or reopened.
4. Each deploy writes what it published to `data/published.txt` on the site. Once an hour `site-check.yml` compares that with the label and the branch's latest commit, and starts `Pages` when they differ, because GitHub starts no `pull_request` workflow while the pull request has merge conflicts.
5. Pull requests from forks are never published. Two labelled pull requests are an error, and the site stays as it is.

Rejected: a manual run that picks a branch (the next merge to `main` replaces it, and pushes do not republish); a repository variable (a settings page, and changing it starts nothing); a file naming the branch (a commit to `main` for each switch); allowing `pull_request_target` in the repository's Actions policy (it runs despite conflicts, but reopens a trigger GitHub closed for safety).

## Consequences

- Switching is one change on the pull request, and the label shows which one is on. Any branch needs an open pull request, a draft is enough.
- While the label is on, merges to `main` wait to be seen until it comes off.
- If the chosen commit fails its checks, the site keeps what it last showed, although the label is on. The failed `Pages` run says so.
- A switch made while the pull request has merge conflicts takes effect at the next hourly check, and so does a push. Running `Pages` on `main` by hand does either at once.
- If a branch keeps failing its checks after being switched on, the hourly check starts `Pages` again each time, and it fails again until the branch is fixed or the label comes off.
- Pushes marked `[skip ci]` (the `populate` data commits) start nothing themselves. On a branch that is switched on the hourly check picks them up, and a label change made while such a commit is the latest can also wait for that check; on `main` they wait for the next publish.
- The workflow files always come from `main`; only the code, pages and data come from the branch. A change to the workflows themselves cannot be tried this way.
- Re-running only the failed jobs of an old `Pages` run publishes what that run chose. Start a new run instead.
- GitHub's deployments list names `main` for every deployment, because the workflow runs there. The notice on the `Pages` run and `data/published.txt` name what was published.
