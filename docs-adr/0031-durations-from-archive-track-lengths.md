---
title: "ADR-0031: Song durations from archive.org track lengths"
status: "Proposed"
date: "2026-12-19"
authors: "David Mitchell (owner, decisions 2026-12-13 and 2026-12-19); agent (record)"
tags: ["architecture", "decision", "data"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed 2026-12-19 with W-0090. Accepted when PR 11 merges. An exception to [ADR-0027](0027-shows-only-recordings-removed.md), which keeps recordings out of the catalogue.

## Context

The song-length view (W-0066) needs a duration per performance, and no show source gives one. The owner allowed durations from recording track listings on 2026-12-13 (one recording per show, soundboard first, storing only a duration per performance, never the recordings) and chose to build it on 2026-12-19, after the W-0069 spike found a recording for about 51 of 52 sampled shows from 1970 on.

## Decision

1. `python -m src.main durations` reads archive.org through `src/fetch.py`: one search per month lists the month's Grateful Dead recordings, then up to 4 of a date's recordings (soundboards first) are read, and the one that times the most setlist songs is kept. On a date with two shows only a recording whose identifier says early or late is used, so one recording never times two shows.
2. Only VBR MP3 track lengths are read: archive.org derives them for every recording, while some original formats report wrong lengths (a Shorten track listed at 115 s plays for 185 s).
3. Tracks are paired with the chosen setlist by name, keeping both in order and pairing as many as possible, so a recording of one set pairs with that set. A duplicate MP3 copy of a track is read once. A track that names two songs (a medley in one track) times neither. A track whose title ends in a segue mark is stored with `segue` set, so a view can flag that its time includes the transition.
4. Two files in `extracts/`, outside the catalogue's `data/` export: `durations.csv` (show date and number, recording id, track file, setlist position, song id, seconds, segue) and `duration_shows.csv` (show date and number, recording id, setlist songs, songs timed, date checked). A show in the second file is not asked again, so a stopped run resumes; a show whose request failed is not written there, so the next run asks again.
5. It is a build-time extract run by hand, like the Last.fm extract, not a connector in the monthly populate run: it adds no facts or setlists and has no say in precedence.

## Consequences

- The recording identifier is stored only to say where each duration came from; no recording, track file or audio is stored, so ADR-0027's scope holds.
- A full run is about 300 searches and 2,000 to 2,500 metadata requests at the fetcher's 1.5 second floor, roughly an hour.
- Durations follow the setlist chosen when the run was made; a later change of setlist precedence can leave a position pointing at another song, so the site joins on both position and song id.

## Alternatives

- A connector in the populate run: it would put durations through the fact and conflict model, which is built for show attributes, not one number per performance from one chosen recording.
- deadlists durations: W-0057 notes a duration field, but its detail pages are not understood yet and cover fewer shows.
