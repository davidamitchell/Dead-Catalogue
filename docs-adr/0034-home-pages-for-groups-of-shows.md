---
title: "ADR-0034: Home pages for shows and for groups of shows"
status: "Proposed"
date: "2026-12-28"
authors: "David Mitchell"
tags: ["architecture", "decision"]
supersedes: ""
superseded_by: ""
---

## Status

Proposed 2026-12-28 with W-0142 to W-0146. Extends ADR-0032 from songs to shows, people, states and provinces, months and seasons.

## Context

ADR-0032 built the frame and song pages. The other kinds raise questions it did not: which shows count, how a show gets a state, where seasons start, what "played least" means, and who checks that several thousand generated pages are valid HTML.

## Decision

1. `python -m src.main site` writes each kind into its own folder under `docs/` (`--pages` names the parent): `shows/`, `people/`, `states/`, `months/`, `seasons/` beside `songs/`. None is committed.
2. **Which shows count.** A show page exists for every show held, with or without a setlist, and a group counts every show. Song figures use only shows with a setlist, as the views do. A group's page gives both numbers. A show page's run is found by the Runs view's rule but over every show held, so it can name a night that the Runs view, which compares setlists, leaves out. A show with no identified songs has nothing to chart, so its page has no chart.
3. **Groups.** Months, seasons, states and people are all sets of shows (`src/groups.py`), so they share landing pages, facts and links between kinds (`src/grouppages.py`). Months, seasons and states have the same page; a person's page has its own sections (`src/peoplepages.py`).
4. **State of a show** (`src/places.py`): the code ending the location precedence chose (ADR-0020); otherwise the one code its other sources give; otherwise, when every source names only a city, the one code any source gives that city at other shows. A show none of these settles is listed under "No state or province recorded". There are no fixes for single shows or cities; the codes and names are in `config/places.yaml`.
5. **Seasons are whole months**: winter is December to February. A season's page then adds up to its months' pages. Solstice dates would need cut-off days and add nothing the data can show.
6. **More and less than expected.** A raw count of least played songs lists songs that were never played. Each song is compared with what the same years give: for each year, its share of that year's shows times the group's shows that year, summed. This also stops a group being credited with the songs of the years it happens to fall in.
7. **The build checks its output.** `write_pages` reads every page against HTML's nesting rules (`src/markup.py` lists those checked and not checked) and stops before writing the folder when one fails, so a broken page is never deployed.
8. Song pages link to the show pages, which mark the song by its address, instead of to One show. One show keeps the segue and return arcs, and the two link to each other.

Rejected: waiting for canonical venues to give states (W-0068 is a later phase, and the location strings settle nearly every show); solstice seasons; a minimum number of plays for the least played list (an arbitrary cut); an HTML validator package (a new dependency where the standard library's parser is enough for the rules that matter here).

## Consequences

- The site build writes several thousand more small files and takes a few seconds longer.
- Venue names on state pages are the sources' own, so one venue can appear under two names until W-0068.
- A person's page counts songs first and last played inside their stints. For the founders that is nearly every song first played, and most of those last played.
