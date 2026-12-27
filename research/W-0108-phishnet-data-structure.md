# What phish.net's data structure can teach this site (W-0108)

2026-12-20. phish.net is a fan database of Phish shows with pages for songs, shows, venues, tours and band members, all linked to each other. This write-up covers how it structures and links its data, and what this site could use. Visual design is out of scope: phish.net stays a poor example for that (W-0106).

**How it was read.** On 2026-12-20 I opened 12 phish.net pages, one at a time with pauses between them, in a browser emulating an iPhone 13: two song pages, one song's history tab, the song list, a show page, a venue page, a tour page, the show browser, the charts index, the largest-gaps chart, the jam charts and the timeline. I also read the link lists on three of them. The site's robots.txt allows general visitors but blocks Anthropic's crawlers and AI-training crawlers, and it marks content for reference use with no training. So this file describes the structure and copies no data beyond short examples.

---

## Summary

phish.net has the shape the owner asked for in W-0099: one page per resource, every resource linked to the others, and many lists that slice the same data. Four things in it fit our data and would add to or extend W-0099:

1. **A song page that opens with sentences.** It says what share of shows played the song, when it was last played and how many shows ago, and how often it comes round ("played approximately once every 3.4 shows").
2. **Gap counted in shows, not days.** W-0099 has only each song's longest absence. phish.net uses the gap everywhere: on every performance row, on the song list, and as a "largest gaps" chart of the shows that brought songs back.
3. **Links that keep your place.** A song's performance row opens the show with that song highlighted (`?highlight=<song id>`).
4. **A show browser that slices by year, month, day and weekday.** Each show page also has "on this date" and previous, next and random show.

What does not fit: ratings, reviews, jam charts, teases, albums and tours. None of these is in our data. Listening links wait on the phase 2 policy ("Not yet": surfacing things to listen to).

---

## Resource kinds and their addresses

| Kind | Address pattern | What the page holds | Links out to |
|---|---|---|---|
| Song | `/song/<slug>`, with tabs `/history`, `/lyrics` and `/jamcharts?song=<slug>` | Lead sentences (share of shows, last played and shows since, average interval). Then every performance as a table: date, venue, gap, set, song before, song after, notes. It has a search box and page sizes 25, 50, 100, 250 or all. The history tab has a facts box (debut, last played, current gap, writers, historian) and an essay. | Each show (with the song highlighted), venue, the songs before and after, jam chart, albums |
| Show | `/setlists/<artist>-<month>-<day>-<year>-<venue>-<city>-<state>-<country>.html` | The setlist by set, with segues marked `>` and `->` and footnotes. Then a show rating, jam chart versions, teases, "debut years (average)", song distribution by album, "on this date" in other years, performers, listen links, the tour it was part of, and reviews. | Every song, venue, tour, previous, next and random show, other shows on the same date, phish.in and Relisten |
| Venue | `/venue/<id>/<Name>` | Every date at the venue, side projects included | Each show |
| Tour | `/tour/<id>-<year>-<name>.html` | Its shows grouped by month, with venue and city | Each show, all tours |
| Show browser | `/setlists/phish/`, with jump filters on year, month, day of month, weekday and artist | Full setlists, 50 per page, with a jump-to-year row | Each show |
| Song list | `/song` | Every song with times played and current gap. It filters by originals, covers or aliases, and by band member. | Each song |
| Band member | `/shows/featuring/<member>/`, `/sideshows/<member>/` | That member's shows and side projects | Each show |
| Charts | `/charts`, `/music/gaps`, `/music/ratings`, `/jamcharts` | 23 named lists: debuts, bustouts, longest versions, openers, guests, teases, twenty-minute jams and more. Largest gaps ranks shows by the average gap of the songs they brought back. Jam charts list curated versions with timings and a note. | Shows, songs |

---

## What this site could use

Each row names the backlog item it bears on, or why it does not fit. "Our data" means what `data/` and `extracts/` hold today.

| phish.net feature | Fits our data? | Use here | Item |
|---|---|---|---|
| Song page leads with sentences: share of shows, last played and shows since, average interval | Yes: performances give every count | Open each song page with these sentences before its tables. It answers the owner's "don't bury the lead". Our data ends in 1995, so "shows since" becomes "shows before the band's last show". | W-0099 |
| Gap in shows on every performance row, and the current gap on the song list | Yes | A gap column on the song page's performance list and on the songs landing page. W-0099 already counts the longest absence in shows. | Adds to W-0099's Outcome |
| Performance table with set, song before, song after and notes | Yes: `position`, `set_label` and `segue` in performances | The song page gets a performance list (W-0099 has none yet) with set, before and after (with `>` for a segue), each row linking to the show. | Adds to W-0099's Outcome |
| Show link highlights the song you came from (`?highlight=`) | Partly: the One show page exists, but it takes its show from the address hash (`show.html#<date>-<n>`) and has no way to mark a song | Link from a song row to the show with the song marked, so you don't lose your place. The show page must read a second part of the address. | Adds to W-0099; the address form is W-0102's choice |
| Previous, next and random show, and "on this date" in other years | Yes: every show has a date. One show already has previous and next. | Add random and on-this-date to the show page. | New item (show resource page), after W-0099 |
| Show browser filtered by year, month, day and weekday | Yes: derived from the date | Month is already a W-0099 resource kind. Weekday is not: it could be a resource kind or a filter. | W-0099 (months), new for weekday |
| "Debut years (average)" for each show | Yes: from each song's first play | One number per show for how old its repertoire was. It sits next to the Oddities score. | New item, after W-0099 |
| Largest gaps: shows ranked by the songs they brought back | Yes | Repertoire already ranks songs by their longest absence, and Oddities measures surprise against the prior 12 months. A bustouts list differs by ranking shows: the shows that brought songs back after the longest gaps, counted in shows. | New item |
| Charts index of named lists | Partly: our index already lists each view as a question | Name each list by what it ranks (openers, debuts, longest versions, bustouts), as phish.net does. Most of ours already exist as views: Slots, Year in review, Song length, Repertoire. | Index page, no item yet |
| Venue page listing every date | After canonical venues | Same shape: every show at one venue, each linked. | W-0068, then W-0099 venues |
| Band member pages | Partly: personnel facts exist, but one musician appears under several instrument strings | Needs person identity first. W-0099 already leaves people off for now. | W-0099 Notes |
| Readable addresses (`/song/tweezer`) | Yes | Name song pages by a slug of the song name, not the internal id (`jb-984`), so links read and can be typed. A slug of each of the 440 names has no collisions (review check). | Adds to W-0099's Outcome |
| Search box and page size on long lists | Yes | A find box and "all" on the songs landing page. The Repertoire page already has a find box. | Adds to W-0099's Outcome |
| Ratings, reviews, jam charts, teases | No: not in our data, and community-made | Does not fit. headyversion is the Grateful Dead analogue for curated versions (W-0106), and listening waits on the phase 2 policy. | None |
| Albums ("song distribution by album") | No: only the official-release tag | Does not fit until release mapping, which the phase 2 policy defers. | None |
| Tours | No: our data has runs (computed), not tours | Runs already cover multi-night stands. Tours need a source. | None |
| Listen links (phish.in, Relisten) | Not yet | Phase 2 policy says "Not yet". | None |

---

## Limits

- One visit to 12 pages. The song performance table is drawn by a script after the page loads; its columns were read in the browser, not from the page source. Pages behind a login (collections, attendance) were not read.
- The structure was read from page text and links, not from phish.net's API documentation.
- "Fits our data" was checked against the column names in `data/` and `extracts/`, not by building anything.
