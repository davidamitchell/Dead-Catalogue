---
title: "ADR-0032: Resource pages are HTML files written by the site build"
status: "Proposed"
date: "2026-12-21"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed 2026-12-21 with W-0099 (song pages). Amends ADR-0029: the site build now writes pages as well as data files. Amended by ADR-0034 (2026-12-28): `--pages` now names the folder that holds every group's pages (default `docs`), the template lives in `src/pages.py`, and the other groups' folders are gitignored too. Extended to every page of the site by ADR-0036 (2026-12-28).

## Context

The owner asked for a page per resource (songs first), "showing it in context with stats relationships charts". The views are single pages that fetch JSON and draw with a script. A page per song (416 songs) built the same way would need a script and a data file per song, and its content would not be there without the script. ADR-0011 keeps derived output out of git, and ADR-0029 builds the derived files in the Pages workflow.

## Decision

1. `python -m src.main site` writes, besides the view data in `docs/data/`, real HTML pages into `docs/songs/` (`--pages`): a landing page in three orders (`index.html` by name, `by-shows.html`, `by-first.html`) and one page per song at `<song id>.html`.
2. Every page comes from one template in `src/songpages.py`, with the site's navigation and stylesheet. Pages carry their content as HTML, so they read with no script; sorting is three files, not a script.
3. Each figure follows the definition of the view that shows it: shows, first and last play and the longest absence come from Repertoire's `song_lives`, slots from Slots' `song_slots`, neighbours from Song walker's `count_transitions`; medians use Song length's thresholds (`length_min_song`, `length_min_year`). A test checks the figures on a small case; a page that disagrees with its view is a defect.
4. `docs/songs/` is gitignored, like `docs/data/`; the Pages workflow builds both on every deploy.

## Consequences

- Song pages work without a script and can be linked by address.
- The build takes longer by the time to write about 420 small files.
- Another resource kind (shows, venues, years) adds pages through the same template.
- A song's address is its id; W-0121 adds addresses made from the song's name.
