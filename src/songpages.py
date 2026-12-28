"""Song resource pages (W-0099, ADR-0032): real HTML files written by the site build.

One template for every page. The songs landing page lists every matched song with its shows
played and first and last year, in three orders, each its own file so sorting needs no
script. Each song's page gives its stats, its neighbours and the songs it shares shows with,
and small charts that link to the views holding more. Every figure is computed the way its
view computes it: shows, first and last play and the longest absence as Repertoire does
(`song_lives`), the slot as Slots does (`song_slots`), length as Song length does (a song
needs `length_min_song` timed performances), neighbours as Song walker does
(`count_transitions`). The template and the writing are in
`src/pages.py`.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from datetime import date
from html import escape
from itertools import groupby
from urllib.parse import quote

from src.markup import Html, join, tag
from src.pages import (
    bar_rows,
    measure,
    minutes,
    more,
    page,
    show_href,
    show_when,
    slug,
    stats,
    year_bars,
    year_link,
)
from src.repertoire import SongLife, song_lives
from src.showbook import Play, Show
from src.slots import SLOTS, song_slots
from src.transitions import count_transitions

SLOT_LABELS = {
    "show_opener": "Show opener",
    "set_opener": "Set opener",
    "mid_set": "Mid-set",
    "set_closer": "Set closer",
    "encore": "Encore",
    "unlabelled": "No set label",
}
TOP = 5
SORTS = (
    ("index.html", "Name"),
    ("by-shows.html", "Shows played"),
    ("by-first.html", "First year"),
)


def addresses(lives: dict[str, SongLife]) -> dict[str, str]:
    """Each song's name address; a name whose address another song already has keeps its id."""
    taken: Counter[str] = Counter(slug(life.name) for life in lives.values())
    return {
        song: (slug(life.name) if taken[slug(life.name)] == 1 and slug(life.name) else song)
        for song, life in lives.items()
    }


def _median(xs: list[float]) -> float:
    s = sorted(xs)
    mid = len(s) // 2
    return s[mid] if len(s) % 2 else (s[mid - 1] + s[mid]) / 2


GAP_UNITS = """    <div class="gap-units seg" role="group" aria-label="Gap counted in" hidden>
      <button type="button" data-unit="shows" aria-pressed="true">Gap in shows</button>
      <button type="button" data-unit="days" aria-pressed="false">Gap in days</button>
    </div>
"""

FIND_SCRIPT = """  <script>
  // The find box (W-0116): hides the songs whose name does not hold the text. Without a script
  // every song stays listed.
  (() => {
    const find = document.getElementById("find");
    const count = document.getElementById("shown");
    const rows = [...document.querySelectorAll("#songs li")];
    find.closest(".controls").hidden = false;
    find.oninput = () => {
      const q = find.value.trim().toLowerCase();
      let n = 0;
      for (const li of rows) {
        const hit = !q || li.dataset.name.includes(q);
        li.hidden = !hit;
        n += hit;
      }
      count.textContent = n === rows.length ? "" : `${n} of ${rows.length} songs`;
    };
  })();
  </script>"""

GAP_SCRIPT = """  <script>
  // The gap setting (W-0115, W-0116): shows or days, kept in the address with replaceState, so the
  // back button still leaves the page in one press. Without a script the gap is in shows.
  (() => {
    const box = document.querySelector("[data-gap]");
    const set = (unit) => {
      box.dataset.gap = unit;
      for (const b of document.querySelectorAll("[data-unit]")) b.setAttribute("aria-pressed", String(b.dataset.unit === unit));
      // The sort links carry the setting, so changing the order keeps the gap unit.
      for (const a of document.querySelectorAll("nav.sorts a")) {
        const to = new URL(a.href);
        if (unit === "days") to.searchParams.set("gap", "days"); else to.searchParams.delete("gap");
        a.href = to;
      }
      const url = new URL(location.href);
      if (unit === "days") url.searchParams.set("gap", "days"); else url.searchParams.delete("gap");
      history.replaceState(null, "", url);
    };
    for (const b of document.querySelectorAll("[data-unit]")) b.onclick = () => set(b.dataset.unit);
    document.querySelector(".gap-units").hidden = false;
    set(new URL(location.href).searchParams.get("gap") === "days" ? "days" : "shows");
  })();
  </script>"""


def _year_chart(life: SongLife, shows_per_year: dict[int, int]) -> str:
    """Share of each year's shows that played the song, as bars, 1965 to 1995 (Repertoire's measure)."""
    share = {y: life.per_year.get(y, 0) / n if n else 0 for y, n in shows_per_year.items()}
    peak = max(share.values(), default=0)
    label = (
        f"{life.name}: share of shows played per year, highest {peak:.0%}"
        if peak
        else f"{life.name}: not played"
    )
    return year_bars(share, f"highest {peak:.0%}", label)


def performances(
    life: SongLife,
    rows: list[tuple[Show, Play, Play | None, Play | None]],
    lives: dict[str, SongLife],
    song_href: Callable[[str], str],
) -> str:
    """Every performance of a song (W-0115): date, venue, set, the rows before and after it in
    the set with segue marks, and the gap since the previous performance in shows (Repertoire's
    count of shows with a setlist between plays) and in days."""

    def neighbour(p: Play | None, edge: str) -> str:
        if p is None:
            return f'<span class="muted">{edge}</span>'
        name = escape(p.name)
        return f'<a href="{song_href(p.song)}">{name}</a>' if p.song in lives else name

    here = song_href(life.song).removesuffix(".html")
    out = []
    previous: Show | None = None
    gaps = iter(life.gaps)
    for show, p, prev, nxt in rows:
        if previous is None:
            shows_gap = days_gap = "debut"
        elif previous is show:
            shows_gap = days_gap = "same show"
        else:
            shows_gap = str(next(gaps))
            days = (date.fromisoformat(show.date) - date.fromisoformat(previous.date)).days
            days_gap = f"{days} days" if days != 1 else "1 day"
        into = " &gt;" if prev is not None and prev.segue else ""
        out_mark = " &gt;" if p.segue else ""
        out.append(
            f'      <tr><td><a href="{show_href(show, here)}"><time>{show.date}</time></a></td>'
            f'<td class="venue">{escape(show.venue)}</td>'
            f"<td>{escape(p.set_label or 'No set label')}</td>"
            f"<td>{neighbour(prev, 'set start')}{into}</td><td>{out_mark.strip()} {neighbour(nxt, 'set end')}</td>"
            f'<td class="num"><span class="g-shows">{shows_gap}</span><span class="g-days">{days_gap}</span></td></tr>'
        )
        previous = show
    return f"""    <h2>Every performance</h2>
    <p class="chart-sub">{len(rows)} performances in {life.shows} shows, {life.first[:4]} to {life.last[:4]}; gap since the previous one</p>
    <details class="perf-box"><summary>Every performance ({len(rows)})</summary>
{GAP_UNITS}    <div class="scroll" id="perf" data-gap="shows"><table class="perf">
      <thead><tr><th>Date</th><th>Venue</th><th>Set</th><th>Before</th><th>After</th><th class="num">{measure("Gap", "gap-between-plays")}</th></tr></thead>
      <tbody>
{chr(10).join(out)}
      </tbody>
    </table></div>
    </details>"""


def song_pages(
    shows: list[Show],
    non_song: frozenset[str],
    length_min_song: int,
    min_expected: float,
    length_min_year: int = 1,
) -> dict[str, str]:
    """Every song page and the landing pages, as file name to HTML."""
    lives = {life.song: life for life in song_lives(shows, non_song)}
    named = addresses(lives)

    def song_href(song: str) -> str:
        return f"{named[song]}.html"

    slots = song_slots(shows, non_song)
    found = count_transitions(shows, non_song, min_expected)
    shows_per_year = Counter(int(s.date[:4]) for s in shows)
    seconds: dict[str, list[float]] = {}
    together: dict[str, Counter[str]] = {song: Counter() for song in lives}
    for show in shows:
        present = sorted({p.song for p in show.plays if p.song in lives})
        for p in show.plays:
            if p.song in lives and p.seconds is not None:
                seconds.setdefault(p.song, []).append(p.seconds)
        for a in present:
            for b in present:
                if a != b:
                    together[a][b] += 1
    # Every performance, in show order: the show, the play's set, and its neighbours in the set.
    played: dict[str, list[tuple[Show, Play, Play | None, Play | None]]] = {s: [] for s in lives}
    for show in sorted(shows, key=lambda s: (s.date, s.number)):
        for _, set_plays in groupby(show.plays, key=lambda p: p.set_label):
            in_set = list(set_plays)
            for i, p in enumerate(in_set):
                if p.song in lives:
                    prev = in_set[i - 1] if i else None
                    nxt = in_set[i + 1] if i + 1 < len(in_set) else None
                    played[p.song].append((show, p, prev, nxt))
    before: dict[str, Counter[str]] = {song: Counter() for song in lives}
    after: dict[str, Counter[str]] = {song: Counter() for song in lives}
    for (a, b), edge in found.edges.items():
        if a in lives and b in lives:
            after[a][b] += edge.count
            before[b][a] += edge.count

    def top(counter: Counter[str]) -> list[tuple[str, int]]:
        return sorted(counter.items(), key=lambda kv: (-kv[1], lives[kv[0]].name))[:TOP]

    def linked(rows: list[tuple[str, int]], empty: str) -> str:
        if not rows:
            return f'    <p class="muted">{escape(empty)}</p>'
        items = "\n".join(
            f'      <li><a href="{song_href(s)}"><span>{escape(lives[s].name)}</span>'
            f'<span class="count">{n}</span></a></li>'
            for s, n in rows
        )
        return f'    <ul class="links">\n{items}\n    </ul>'

    pages: dict[str, str] = {}
    for song, life in lives.items():
        slot_counts: Counter[str] = Counter()
        if song in slots:
            for c in slots[song].by_year.values():
                slot_counts.update(c)
        slot = max(SLOTS, key=lambda k: (slot_counts[k], -SLOTS.index(k))) if slot_counts else None
        timed = seconds.get(song, [])
        median = _median(timed) if len(timed) >= length_min_song else None
        gap = life.longest_gap
        mine = [x[0] for x in played[song]]
        first_show, last_show_of_song = mine[0], mine[-1]
        here = named[song]

        def at(show: Show, here: str = here) -> Html:
            """The show, at this song."""
            return tag("a", show_when(show), href=show_href(show, here))

        facts: list[tuple[str, str]] = [
            ("Shows played", str(life.shows)),
            ("First show", at(first_show)),
            ("Last show", at(last_show_of_song)),
            (
                measure("Longest absence", "longest-absence"),
                join(
                    f"{gap.shows} shows, ",
                    at([x for x in mine if x.date == gap.before][-1]),
                    " to ",
                    at(next(x for x in mine if x.date == gap.after)),
                )
                if gap
                else "None: played once",
            ),
            (
                measure("Slot most often filled", "slot"),
                f"{SLOT_LABELS[slot]} ({slot_counts[slot]} of {sum(slot_counts.values())} plays)"
                if slot
                else "None",
            ),
            (
                measure("Median length", "length"),
                f"{minutes(median)} over {len(timed)} timed performances"
                if median is not None
                else f"Not given: {len(timed)} timed performances, under {length_min_song}",
            ),
        ]
        span = f"{min(shows_per_year)} to {max(shows_per_year)}"
        charts = [
            "    <h2>By year</h2>",
            f'    <p class="chart-sub">Share of each year\'s shows that played the song (%), {span}</p>',
            _year_chart(life, shows_per_year),
            more(f"../repertoire.html?song={quote(life.name)}", "Every song by year in Repertoire"),
        ]
        if slot_counts:
            charts += [
                "    <h2>Where in the show</h2>",
                '    <p class="chart-sub">Plays in each slot (count), all years</p>',
                bar_rows(
                    [
                        (SLOT_LABELS[k], slot_counts[k], str(slot_counts[k]))
                        for k in SLOTS
                        if slot_counts[k]
                    ],
                    (measure("Slot", "slot"), "Plays"),
                ),
                more(f"../slots.html?song={quote(life.name)}", "Every song's slots in Slots"),
            ]
        rows: list[tuple[str, int, str]] = []
        if median is not None:
            by_year: dict[str, list[float]] = {}
            for show in shows:
                for p in show.plays:
                    if p.song == song and p.seconds is not None:
                        by_year.setdefault(show.date[:4], []).append(p.seconds)
            # A year needs `length_min_year` timed performances, as in Song length.
            kept = {y: xs for y, xs in sorted(by_year.items()) if len(xs) >= length_min_year}
            rows = [
                (year_link(y), round(_median(xs)), minutes(_median(xs))) for y, xs in kept.items()
            ]
        if median is not None and rows:
            charts += [
                f"    <h2>{measure('Length', 'length')}</h2>",
                f'    <p class="chart-sub">Median length by year (minutes), {min(kept)} to {max(kept)}</p>',
                bar_rows(rows, ("Year", "Median")),
                more(
                    f"../lengths.html#{quote(life.name)}", "Every timed performance in Song length"
                ),
            ]
        body = f"""    <p class="crumb"><a href="index.html">Songs</a></p>
    <h1>{escape(life.name)}</h1>
{stats(facts)}
    <h2>Comes after</h2>
    <p class="chart-sub">The songs most often played just before it in a set (count)</p>
{linked(top(before[song]), "No song came before it in a set.")}
    <h2>Goes to</h2>
    <p class="chart-sub">The songs most often played just after it in a set (count)</p>
{linked(top(after[song]), "No song followed it in a set.")}
{more(f"../walker.html?song={quote(life.name)}", "Walk from song to song in Song walker")}
    <h2>Shares shows with</h2>
    <p class="chart-sub">The songs most often in the same show (shows)</p>
{linked(top(together[song]), "It never shared a show with another song.")}
{chr(10).join(charts)}
{performances(life, played[song], lives, song_href)}
{more("../glossary.html", "What each measure means")}"""
        # The page lives at its name address; its id address serves the same page (W-0121).
        html_text = page(life.name, body, canonical=song_href(song), script=GAP_SCRIPT)
        pages[song_href(song)] = html_text
        pages[f"{song}.html"] = html_text

    # The gap at the end of the data (W-0116): shows after the song's last performance, and days
    # from it to the band's last show.
    in_order = sorted(shows, key=lambda s: (s.date, s.number))
    last_show = in_order[-1]
    position = {id(show): i for i, show in enumerate(in_order)}

    def end_gap(song: str) -> tuple[str, str]:
        final = played[song][-1][0]
        after = len(in_order) - position[id(final)] - 1
        days = (date.fromisoformat(last_show.date) - date.fromisoformat(final.date)).days
        return (
            f"{after} shows" if after != 1 else "1 show",
            f"{days} days" if days != 1 else "1 day",
        )

    ordered = {
        "index.html": sorted(lives.values(), key=lambda x: (x.name.lower(), x.song)),
        "by-shows.html": sorted(lives.values(), key=lambda x: (-x.shows, x.name.lower())),
        "by-first.html": sorted(lives.values(), key=lambda x: (x.first, x.name.lower())),
    }
    for name, listed in ordered.items():
        sorts = "\n".join(
            f'      <a href="{href}"{' aria-current="true"' if href == name else ""}>{label}</a>'
            for href, label in SORTS
        )
        items = "\n".join(
            f'      <li data-name="{escape(x.name.lower())}"><a href="{song_href(x.song)}"><span>{escape(x.name)}</span>'
            f'<span class="count">{x.shows} shows, {x.first[:4]} to {x.last[:4]}; gap '
            f'<span class="g-shows">{end_gap(x.song)[0]}</span><span class="g-days">{end_gap(x.song)[1]}</span>'
            "</span></a></li>"
            for x in listed
        )
        body = f"""    <h1>Songs</h1>
    <div class="lead" id="lead" data-page="songs" role="group" aria-label="Key figures"></div>
    <p class="chart-sub">{len(listed)} songs: shows played, first and last year, gap from the last performance to {last_show.date}</p>
    <nav class="sorts" aria-label="Sort by">
{sorts}
    </nav>
    <div class="controls" hidden><label class="check">Find <input type="search" id="find" class="find" placeholder="song name"></label> <span id="shown" aria-live="polite"></span></div>
{more("bustouts.html", "Bustouts: shows that brought a song back after the longest gap")}
{GAP_UNITS}    <ul class="links" id="songs" data-gap="shows">
{items}
    </ul>"""
        pages[name] = page(
            "Songs",
            body,
            "songs/index.html",
            script=FIND_SCRIPT
            + "\n"
            + GAP_SCRIPT
            + '\n  <script src="../js/links.js"></script>\n  <script src="../js/lead.js"></script>',
        )
    pages["bustouts.html"] = bustouts(lives, played, song_href)
    return pages


BUSTOUT_ROWS = 100


def bustouts(
    lives: dict[str, SongLife],
    played: dict[str, list[tuple[Show, Play, Play | None, Play | None]]],
    song_href: Callable[[str], str],
) -> str:
    """Shows ranked by the songs they brought back after the longest gaps (W-0120). Both rankings,
    by shows and by days, are in the page; the gap setting picks which one is seen."""
    back: dict[int, tuple[Show, list[tuple[str, int, int]]]] = {}
    for song, rows in played.items():
        seq: list[Show] = []
        for show, *_ in rows:
            if not seq or seq[-1] is not show:
                seq.append(show)
        for (a, b), gap in zip(zip(seq, seq[1:], strict=False), lives[song].gaps, strict=True):
            days = (date.fromisoformat(b.date) - date.fromisoformat(a.date)).days
            back.setdefault(id(b), (b, []))[1].append((song, gap, days))

    def table(unit: str) -> str:
        def size(x: tuple[str, int, int]) -> int:
            return x[1] if unit == "shows" else x[2]

        ranked = sorted(
            back.values(), key=lambda sb: (-max(map(size, sb[1])), sb[0].date, sb[0].number)
        )[:BUSTOUT_ROWS]
        # A row names each song whose gap would itself put the show on the list.
        floor = max(map(size, ranked[-1][1])) if ranked else 0
        out = []
        for show, found in ranked:
            found = sorted((x for x in found if size(x) >= floor), key=lambda x: -size(x))
            names = ", ".join(
                f'<a href="{song_href(x[0])}">{escape(lives[x[0]].name)}</a> ({size(x)})'
                for x in found
            )
            out.append(
                f'      <tr><td><a href="{show_href(show, song_href(found[0][0]).removesuffix(".html"))}"><time>{show.date}</time></a></td>'
                f'<td class="venue">{escape(show.venue)}</td>'
                f"<td>{names}</td></tr>"
            )
        return f"""    <div class="scroll g-{unit}"><table class="perf">
      <thead><tr><th>Date</th><th>Venue</th><th>Brought back (gap in {unit})</th></tr></thead>
      <tbody>
{chr(10).join(out)}
      </tbody>
    </table></div>"""

    body = f"""    <p class="crumb"><a href="index.html">Songs</a></p>
    <h1>Bustouts</h1>
    <p class="chart-sub">The {BUSTOUT_ROWS} shows that brought a song back after the longest gap, longest first; each song's gap since it was last played</p>
{GAP_UNITS}    <div data-gap="shows">
{table("shows")}
{table("days")}
    </div>
{more("../repertoire.html", "Songs ranked by their longest absence in Repertoire")}
{more("../glossary.html", "What each measure means")}"""
    return page("Bustouts", body, "songs/index.html", script=GAP_SCRIPT)
