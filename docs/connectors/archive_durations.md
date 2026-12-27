# archive.org durations

Durations only ([ADR-0031](../../docs-adr/0031-durations-from-archive-track-lengths.md)). Run with `python -m src.main durations`; code in `src/durations.py` (pure steps) and `src/durations_run.py` (fetching and files).

- **Describes:** recordings in the `GratefulDead` collection, each with track files that carry a `title` and a `length`.
- **Lookup:** `advancedsearch.php` with `collection:GratefulDead AND date:[month-01 TO month-31]`, fields `identifier` and `date`; then `/metadata/<identifier>/files`.
- **Identifiers:** recording identifiers such as `gd1977-05-08.sbd.miller...`; a soundboard has `sbd` in its identifier, which is the only signal used to prefer one.
- **Naming:** track titles carry numbers ("01 - Tuning"), dates ("gd84-04-30 02 Iko Iko"), segue marks (">", "->") and note marks ("*", "#"); `clean` strips them before matching.
- **Checks and gaps:** before 1970 about half the sampled shows have a recording, and 1960s tracks often hold several songs; set-only recordings time part of a show (the run tries up to 4 recordings to find a fuller one); on a date with two shows only recordings named early or late are used. Original-format lengths are not trusted; VBR MP3 lengths are.
- **Access:** robots.txt disallows only `/control/` and `/report/`. Requests go through the shared fetcher (1.5 s floor, server signals first).
- **Trust:** a track's length is the length of the file as cut by the taper, so it includes some applause or tuning at the edges.
