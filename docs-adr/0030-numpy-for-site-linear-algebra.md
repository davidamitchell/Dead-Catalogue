---
title: "ADR-0030: numpy for the site's linear algebra"
status: "Proposed"
date: "2026-12-19"
authors: "David Mitchell"
tags: ["architecture", "decision", "dependency"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed 2026-12-19 with the show map and eras (W-0064). Accepted when PR 11 merges.

## Context

The show map places about 1,900 shows by classical multidimensional scaling of their Jaccard distances, which needs the top eigenvectors of a 1,900 by 1,900 matrix. The eras view reduces monthly song-share vectors to principal components before finding change points. Pure Python can do both by power iteration, but at minutes per build and with hand-written numerics to test. The rest of the package has no numeric dependency.

## Decision

1. Add `numpy` as a runtime dependency, used only by the site views that need linear algebra (`src/showmap.py`, `src/eras.py`).
2. No other scientific package (scipy, scikit-learn, pandas). Change-point search and clustering stay hand-written, since they are short and their rules are defined in the backlog.

## Consequences

- Site builds stay within the current time; the eigen and SVD steps use tested library code.
- One more dependency to install in CI and the Pages workflow; it ships wheels for Python 3.12.
- Results are deterministic up to the sign of each eigenvector; the code fixes the sign so two builds write identical bytes.

## Alternatives

- Pure Python power iteration: no new dependency, but slow and numerically fragile to maintain.
- Computing the map in the browser: moves the cost to every phone that opens the page.
