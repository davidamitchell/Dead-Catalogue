# Baseball Savant: the whole-site approach and how it handles resources (W-0109)

2026-12-20. Baseball Savant is Major League Baseball's public Statcast site. Its search offers seasons from 2008 on [3], with pages for players, teams, games and leagues, dozens of leaderboards, and a search over the raw events. This write-up covers how the site is put together and what this site could use. W-0106 looked at one player page only.

**How it was read.** On 2026-12-20 I fetched a player page [1], the Statcast leaderboard [2], the search page [3], the glossary [4] and robots.txt [5], with pauses between them, and listed their links and form fields. The player page was also opened in a browser emulating an iPhone 13 (in W-0106). Its robots.txt allows all visitors [5].

---

## Summary

Savant is built on one atomic table, one row per pitch, and every page is a view of that table. Four parts of its approach fit our data, where the atomic row is one song played at one show:

1. **One search over the atomic rows.** Statcast Search [3] has 45 filters and a "Group By" control (by player, team, venue, game and others), plus a minimum count and a sort. Our equivalent would be a setlist search: every performance filtered by year, month, venue, set, position, the song before or after, segue and tag, then grouped by song, show, venue or year.
2. **Every number links to its context.** The player page links each metric to a year-to-year leaderboard of that metric (117 links on the Ohtani page [1] when read; 118 on a later read, as the page grows each season) and each game to its game feed (135 links on the same page). A value is never a dead end: it opens the list where that value sits among all others.
3. **Percentile against everyone.** Each player's measures are shown as percentile bars against the league, so what is unusual shows without knowing the raw scales.
4. **Leaderboards as resources.** Each leaderboard is its own page, with its settings in the address (`?year=2026&type=pitcher&min=q`) [2]. A "custom" leaderboard, linked from [2], lets the reader choose the columns.

---

## Resource kinds and addresses

| Kind | Address | What it holds | Links out to |
|---|---|---|---|
| Player | `/savant-player/<name>-<id>`, view in `?stats=<view>` | A summary by season, percentile rankings against the league, then tabs of tables and charts (pitch mix, batted balls, zones) | Each game, each metric's leaderboard, comparison and similarity tools |
| Team, league | `/team/<id>`, `/league` | The same structure at team and league level | Players, leaderboards |
| Game | `/gamefeed?gamePk=<id>` | Every pitch of the game, in order | Players |
| Leaderboard | `/leaderboard/<name>?year=&type=&team=&min=` | One ranked table per measure (sprint speed, swing and take, year to year, park factors, percentile rankings and others); `custom` takes the reader's choice of columns | Players |
| Search | `/statcast_search` with every filter in the query string | Every pitch matching the filters, grouped and sorted as chosen, each row able to open the events and video behind it | Players, games, events |
| Glossary | `/statcast-metrics-context` | What each measure means | Leaderboards |
| Tools | `/comparison-tool`, player similarity, `/visuals/*` | Side-by-side players, nearest players, special charts | Players |

---

## What this site could use

| Savant feature | Fits our data? | Use here | Item |
|---|---|---|---|
| A search over the atomic rows with filters and group-by | Yes: `performances.csv` is one row per song played, with date, set, position, segue; venue, location and tags join from `facts.csv` | A setlist search page: filter performances, group by song, show, venue, year or month, each result row linking to its resource page | New item |
| Every value links to where it sits among all others | Yes, once resource pages exist | On a song page, "longest absence 120 shows" links to the list of all songs by longest absence, with this song marked | W-0099 (adds), W-0102 for the marking |
| Percentile against everyone | Yes | Show each song measure (shows played, longest absence, typical slot, length) as a percentile against all songs, beside the raw value, with a setting for which one leads; and each show measure (oddness, length, debut age) against all shows | W-0099 (adds), Oddities |
| Leaderboards as resources with settings in the address | Yes | Each ranked list (most played, longest absence, longest versions, openers) as its own page whose filters (decade, set, minimum shows) sit in the address | Index and views; W-0102 |
| Custom leaderboard: the reader picks the columns | Yes | A songs table where the reader picks which measures to show | New item, after W-0099's songs landing page |
| Year-to-year change for every measure | Yes | Each measure's change on the year before, as Year in review already does for four numbers | Year in review |
| Glossary page | Yes | One page that defines each measure in plain words, linked from every use. It is the "about" home that W-0113 proposes | W-0113 |
| Video and pitch tracking | No | No equivalent in our data | None |
| Comparison and similarity tools | Partly: Show map places similar shows together | "Shows like this one" and "songs like this one" on resource pages, from the same distances Show map uses | New item, after W-0099 |

## Limits

- The pages were read from their source and link lists; the search was not run.
- Savant draws much of its data with scripts, so counts of links come from the server's page, not what the browser finally shows.

## Sources

All pages fetched 2026-12-20.

1. Player page, Shohei Ohtani: https://baseballsavant.mlb.com/savant-player/shohei-ohtani-660271
2. Statcast leaderboard: https://baseballsavant.mlb.com/leaderboard/statcast
3. Statcast Search: https://baseballsavant.mlb.com/statcast_search
4. Glossary (metrics in context): https://baseballsavant.mlb.com/statcast-metrics-context
5. robots.txt: https://baseballsavant.mlb.com/robots.txt
