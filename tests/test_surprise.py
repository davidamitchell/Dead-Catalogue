"""Surprise and the site file it feeds: rules checked on small hand-made runs of shows."""

from __future__ import annotations

import math
from collections import Counter

import pytest

from src.showbook import Play, Show
from src.site import SiteSettings, surprise_view, write_view
from src.surprise import SurpriseRules, score_shows

RULES = SurpriseRules(
    prior_months=12, min_prior_shows=2, smoothing=0.5, non_song=frozenset({"drums"})
)


def _show(date: str, songs: list[str]) -> Show:
    return Show(date, 1, "Venue", "Place", tuple(Play(s, s.title(), "Set 1", False) for s in songs))


def test_score_and_baseline_match_a_hand_computed_case():
    # Prior for March: a and b twice each (4 appearances); vocabulary known by March is a, b, c.
    shows = [
        _show("1970-01-01", ["a", "b", "drums"]),
        _show("1970-02-01", ["a", "b"]),
        _show("1970-03-01", ["a", "c"]),
    ]
    march = score_shows(shows, RULES)[2]
    bits_a, bits_c = math.log2(5.5 / 2.5), math.log2(5.5 / 0.5)
    assert march.score == pytest.approx((bits_a + bits_c) / 2, abs=1e-3)
    assert march.baseline == pytest.approx(bits_a, abs=1e-3)
    assert [(x.song, x.unheard, x.debut) for x in march.songs] == [
        ("a", False, False),
        ("c", True, True),
    ]


def test_the_window_is_the_whole_months_before_and_thin_windows_get_no_score():
    shows = [
        _show("1969-01-15", ["z"]),  # 13 months before February 1970: outside its window
        _show("1969-02-15", ["a"]),
        _show("1970-01-31", ["a"]),
        _show("1970-02-01", ["a", "z"]),
    ]
    scored = score_shows(shows, RULES)
    assert [s.score is None for s in scored] == [True, True, False, False]
    z = scored[3].songs[1]
    assert (z.song, z.unheard, z.debut) == ("z", True, False)


def test_the_view_file_is_byte_identical_across_builds(tmp_path):
    shows = [_show(f"1970-0{m}-01", ["a", "b"]) for m in range(1, 5)]
    view = surprise_view(shows, SiteSettings(8, RULES))
    first = write_view(tmp_path / "1", "surprise", view).read_bytes()
    assert first == write_view(tmp_path / "2", "surprise", view).read_bytes()


def test_song_lives_count_shows_per_year_and_find_the_longest_gap():
    from src.repertoire import song_lives

    shows = [
        _show("1970-01-01", ["a", "a", "b"]),  # a reprise counts once
        _show("1970-02-01", ["b"]),
        _show("1970-03-01", ["b", "drums"]),
        _show("1971-01-01", ["a"]),
    ]
    lives = {life.song: life for life in song_lives(shows, RULES.non_song)}
    assert set(lives) == {"a", "b"}
    assert lives["a"].per_year == {1970: 1, 1971: 1}
    assert lives["a"].longest_gap is not None
    assert (lives["a"].longest_gap.shows, lives["a"].longest_gap.after) == (2, "1971-01-01")
    # Two plays among four shows: a gap of 2 is the most a random pair can have; chance 1 - 2/4.
    assert lives["a"].longest_gap.chance == pytest.approx(0.5)


def test_transitions_skip_segments_stop_at_set_breaks_and_mark_openers_and_closers():
    from src.transitions import END, START, count_transitions

    plays = (
        Play("a", "A", "Set 1", True),
        Play("drums", "Drums", "Set 1", True),
        Play("b", "B", "Set 1", False),
        Play("c", "C", "Set 2", False),
    )
    found = count_transitions([Show("1970-01-01", 1, "V", "P", plays)], RULES.non_song, 3)
    assert set(found.edges) == {(START, "a"), ("a", "b"), ("b", END), (START, "c"), ("c", END)}
    a_b = found.edges[("a", "b")]
    assert (a_b.count, a_b.segues, a_b.via_segment) == (1, 1, 1)


def test_suites_keep_only_maximal_runs_and_returns_need_songs_between():
    from src.suites import find_returns, find_suites

    shows = [_show(f"1970-0{m}-01", ["a", "b", "c", "d"]) for m in range(1, 4)] + [
        _show("1970-04-01", ["x", "b", "c", "y", "b"]),
    ]
    suites = find_suites(shows, RULES.non_song, 3, 3)
    assert [s.songs for s in suites] == [("a", "b", "c", "d")]
    returns = find_returns(shows, RULES.non_song, 3)
    assert [(r.song, r.shows, r.between) for r in returns] == [("b", 1, ((("c", "y"), 1),))]


def test_slots_skip_segments_and_soundchecks():
    from src.slots import song_slots

    rows = [("s", "Soundcheck"), ("a", "Set 1"), ("b", "Set 1"), ("drums", "Set 1")]
    rows += [("c", "Set 2"), ("d", "Set 2"), ("e", "Set 2"), ("f", "Encore")]
    plays = tuple(Play(s, s, label, False) for s, label in rows)
    found = song_slots([Show("1970-01-01", 1, "V", "P", plays)], RULES.non_song)
    slot = {song: next(iter(s.by_year["1970"])) for song, s in found.items()}
    assert slot == {
        "a": "show_opener",
        "b": "set_closer",
        "c": "set_opener",
        "d": "mid_set",
        "e": "set_closer",
        "f": "encore",
    }
    assert "drums" not in found and "s" not in found
    assert found["a"].position[0] == 1 and found["f"].position[-1] == 1


def test_era_rank_compares_a_show_only_with_shows_near_it_in_time():
    from src.surprise import ShowSurprise, era_ranks

    def scored(date: str, excess: float) -> ShowSurprise:
        return ShowSurprise(_show(date, ["a"]), excess, 0.0, ())

    # An early run with high excess and a late run with low excess: the oddest of each is top.
    items = [scored(f"1969-0{m}-01", 2.0 + m / 10) for m in range(1, 5)]
    items += [scored(f"1985-0{m}-01", 0.1 * m) for m in range(1, 5)]
    items.append(ShowSurprise(_show("1985-05-01", ["a"]), None, None, ()))
    ranks = era_ranks(items, 12, 0)
    assert ranks[3] == 100.0 and ranks[7] == 100.0
    assert ranks[0] == 0.0 and ranks[4] == 0.0
    assert ranks[8] is None


def test_the_typical_show_is_judged_by_the_years_other_shows():
    from src.transitions import typical_shows

    usual = ["a", "b", "c", "d"]
    shows = [_show(f"1980-0{m}-01", usual) for m in range(1, 4)]
    shows.append(_show("1980-04-01", ["d", "c", "b", "a"]))
    found = typical_shows(shows, RULES.non_song, 4, 0.5)
    assert found["1980"][0].date == "1980-01-01"


def test_footprint_and_survival_on_a_small_repertoire():
    from src.repertoire import song_lives
    from src.turnover import footprints, survival

    shows = [
        _show("1970-01-01", ["a", "b"]),
        _show("1971-01-01", ["a", "c"]),
        _show("1972-01-01", ["a", "c"]),
    ]
    lives = song_lives(shows, RULES.non_song)
    rows = {f.year: f for f in footprints(lives)}
    assert (rows[1970].size, rows[1970].effective, rows[1970].turnover) == (2, 2.0, None)
    assert rows[1971].turnover == pytest.approx(2 / 3, abs=1e-3)
    assert rows[1972].turnover == 0.0
    # Rarefaction: a song in every show is always drawn; one in 1 of 4 shows is drawn in 2
    # random shows with chance 1/2. A year with fewer shows than the sample gets none.
    from src.turnover import in_sample

    assert in_sample([4, 1], shows=4, sample=2) == pytest.approx(1.5)
    assert in_sample([1], shows=1, sample=2) is None
    # b ends on its debut day; a and c reach the last year, so they are censored.
    assert survival(lives) == [(0.0, 1.0, 3), (0.0, 0.6667, 3)]


def test_affinity_clusters_a_planted_pair_and_flags_a_segue_pair():
    from src.affinity import affinity, deviation

    def show(day: int, songs: list[str], segue: bool = False) -> Show:
        plays = tuple(Play(s, s, "Set 1", segue) for s in songs)
        return Show(f"1970-01-{day:02d}", 1, "V", "P", plays)

    shows = [show(d, ["a", "b"], segue=True) for d in range(1, 5)]
    shows += [show(d, ["c", "d"]) for d in range(5, 9)]
    found = affinity(shows, RULES.non_song, 4, 0.5)
    at = {s: i for i, s in enumerate(found.songs)}
    assert abs(at["a"] - at["b"]) == 1 and abs(at["c"] - at["d"]) == 1
    ab = tuple(sorted((at["a"], at["b"])))
    assert found.together[ab] == 4 and ab in found.segue_linked
    assert deviation(4, 4, 4, 8) > 0 and deviation(0, 4, 4, 8) < 0


def test_eras_find_a_planted_change_in_the_song_mix_within_two_months():
    from src.eras import find_eras

    shows = []
    for month in range(1, 25):
        year, m = 1970 + (month - 1) // 12, (month - 1) % 12 + 1
        songs = ["a", "b", "c"] if month <= 12 else ["x", "y", "z"]
        shows += [_show(f"{year}-{m:02d}-{d:02d}", songs) for d in (1, 10, 20)]
    eras = find_eras(shows, RULES.non_song, 3, 10, 6)
    assert [e.start for e in eras] == ["1970-01", "1971-01"]


def test_the_show_map_puts_alike_shows_together():
    from src.showmap import show_map

    shows = [_show(f"1970-01-{d:02d}", ["a", "b", "c", "d"]) for d in range(1, 4)]
    shows += [_show(f"1980-01-{d:02d}", ["w", "x", "y", "z"]) for d in range(1, 4)]
    placed = show_map(shows, RULES.non_song, 4)
    xs = [x for _, x, _ in placed]
    assert max(xs[:3]) < min(xs[3:])


def test_a_song_played_again_after_drums_is_a_return():
    from src.suites import find_returns

    plays = tuple(Play(s, s, "Set 2", False) for s in ["a", "drums", "a", "b", "b"])
    found = find_returns([Show("1970-01-01", 1, "V", "P", plays)], RULES.non_song, 3)
    assert [(r.song, r.between) for r in found] == [("a", ((("drums",), 1),))]


def test_a_run_is_consecutive_nights_at_one_venue_and_counts_repeats():
    from src.runs import find_runs

    def at(day: str, venue: str, songs: list[str]) -> Show:
        return Show(day, 1, venue, "P", tuple(Play(s, s, "Set 1", False) for s in songs))

    shows = [at("1980-01-01", "Other", ["a", "b"]), at("1980-01-20", "Other", ["a", "c"])]
    shows += [at("1980-02-01", "Hall", ["a", "b"]), at("1980-02-02", "Hall", ["a", "c"])]
    shows += [at("1980-02-10", "Hall", ["a"])]  # eight days later: not the same run
    runs = find_runs(shows, RULES.non_song, 2, 6)
    assert [len(r.shows) for r in runs] == [2]
    assert runs[0].repeated == ("a",)
    assert runs[0].expected > 0


def test_second_set_flow_reads_the_steps_around_drums_and_space():
    from src.settwo import second_set_flow

    rows = [("x", "Set 1"), ("a", "Set 2"), ("b", "Set 2"), ("drums", "Set 2")]
    rows += [("space", "Set 2"), ("c", "Set 2"), ("d", "Set 2"), ("e", "Encore")]
    plays = tuple(Play(s, s, label, False) for s, label in rows)
    found = second_set_flow(
        [Show("1980-01-01", 1, "V", "P", plays)],
        frozenset({"drums", "space"}),
        frozenset({"drums", "space"}),
    )
    flow = found["1980s"]
    assert (flow.sets, flow.with_drums, flow.before, flow.after) == (1, 1, [2], [2])
    assert {k: list(v) for k, v in flow.stages.items()} == {
        "opener": ["a"],
        "into": ["b"],
        "out": ["c"],
        "closer": ["d"],
    }


def test_lineup_changes_are_dated_at_the_show_and_short_absences_and_guests_are_ignored():
    from dataclasses import replace

    from src.lineup import keyboard_eras, lineup_changes

    def at(day: int, who: set[str], songs: list[str]) -> Show:
        return replace(_show(f"1970-01-{day:02d}", songs), musicians=frozenset(who))

    band, keys = {"g", "w"}, {"g", "w", "k"}
    shows = [at(1, band, ["a"]), at(2, band, ["a"])]
    shows += [at(3, keys | {"guest"}, ["a", "b"]), at(4, keys, ["b"]), at(5, band, ["b"])]
    shows += [at(d, keys, ["b"]) for d in range(6, 9)] + [at(9, band, ["c"])]
    # k misses day 5 (an absence, not a change); the guest's one show is not a stint.
    assert [(c.date, c.joined, c.left) for c in lineup_changes(shows, 1, 3)] == [
        ("1970-01-03", ("k",), ()),
        ("1970-01-09", (), ("k",)),
    ]
    eras = keyboard_eras(shows, ["k"], frozenset(), 1, 3, still_months=0)
    assert [(e.players, e.arrived, e.left) for e in eras] == [
        ((), ("A", "C"), ()),
        (("k",), ("B",), ("A", "B")),
    ]


def test_survival_censors_a_song_still_played_at_the_last_show_in_the_data():
    """W-0061 part 4 (W-0132): a run still going in the last year is censored at the data's
    last show, so it stays at risk past its own last play."""
    from src.repertoire import song_lives
    from src.turnover import survival

    shows = [
        _show("1970-01-01", ["a", "d"]),
        _show("1970-06-01", ["c"]),
        _show("1971-09-01", ["d"]),
        _show("1972-01-01", ["c"]),
        _show("1972-07-01", ["a"]),
    ]
    steps = survival(song_lives(shows, RULES.non_song))
    # d ends 1.66 years after its debut. c last played 1.59 years after its debut, but it was
    # still played in the last year, so it is censored at 1972-07-01 (2.08 years) and is still
    # at risk when d ends: 3 at risk, not 2.
    assert steps[-1][0] == pytest.approx(1.66, abs=0.01)
    assert steps[-1][2] == 3


def test_activity_decays_with_a_half_life_of_the_median_gap():
    """W-0061 Context (W-0131): each play adds 1 and halves every median-gap days."""
    from src.turnover import activity

    shows = [
        ("1970-01-01", frozenset({"a"})),
        ("1970-01-11", frozenset({"a"})),  # gap 10 days
        ("1970-01-21", frozenset({"a", "b"})),  # gap 10 days; median gap is 10
        ("1971-01-01", frozenset({"b"})),
    ]
    act = activity(shows, [1970, 1971])
    assert act.half_life == 10
    # a: 1, then 1 * 0.5 + 1 = 1.5, then 1.5 * 0.5 + 1 = 1.75; mean over 1970's 3 shows.
    assert act.per_year["a"][0] == pytest.approx((1 + 1.5 + 1.75) / 3, abs=1e-3)
    # b in 1971: 1 * 0.5 ** (345 / 10) + 1, almost exactly 1.
    assert act.per_year["b"][1] == pytest.approx(1.0, abs=1e-3)


def test_bust_outs_are_returns_after_at_least_the_gap_and_never_a_debut():
    """W-0061 part 1 (W-0136): a bust-out is a play after at least 100 shows that lack it."""
    from src.repertoire import bust_outs

    days = [f"1970-{1 + i // 28:02d}-{1 + i % 28:02d}" for i in range(220)]
    shows = [
        _show(d, ["x"] + (["a"] if i in (0, 100, 101, 202) else [])) for i, d in enumerate(days)
    ]
    found = bust_outs(shows, RULES.non_song, min_gap=99)
    # 99 shows lack a between plays 0 and 100; 100 shows lack it before play 202.
    assert found["a"] == (days[100], days[202])
    assert bust_outs(shows, RULES.non_song, min_gap=100)["a"] == (days[202],)
    assert "x" not in bust_outs(shows, RULES.non_song, min_gap=100)


def test_year_steps_add_up_to_the_whole_span_transitions():
    """W-0134: the walker rebuilds any window from per-year steps; the full window must match."""
    from src.transitions import count_transitions, year_steps

    shows = [
        _show("1970-01-01", ["a", "b", "c"]),
        _show("1971-01-01", ["a", "c"]),
        _show("1981-01-01", ["b", "a", "c"]),
    ]
    whole = count_transitions(shows, RULES.non_song, 0.5)
    split = year_steps(shows, RULES.non_song)
    summed: dict[tuple[str, str], list[int]] = {}
    for (_, _, a, b), (n, segues, via) in split.steps.items():
        row = summed.setdefault((a, b), [0, 0, 0])
        row[0] += n
        row[1] += segues
        row[2] += via
    assert summed == {k: [e.count, e.segues, e.via_segment] for k, e in whole.edges.items()}
    assert split.shows == {1970: 1, 1971: 1, 1981: 1}
    assert split.shows_with[(1970, "a")] == 1


def test_first_set_openers_skip_segments_and_unlabelled_shows():
    """W-0130: the opener is the first song of the labelled first set."""
    from src.slots import first_set_openers

    def show(date: str, rows: list[tuple[str | None, str]]) -> Show:
        return Show(date, 1, "V", "P", tuple(Play(s, s or "??", lab, False) for s, lab in rows))

    shows = [
        show("1973-01-01", [("drums", "Set 1"), ("a", "Set 1"), ("b", "Set 2")]),
        show("1973-02-01", [("a", "Set 1")]),
        show("1973-03-01", [("b", "Show")]),
        show("1973-04-01", [(None, "Set 1"), ("b", "Set 1")]),
    ]
    found = first_set_openers(shows, frozenset({"drums"}))
    assert found == {1973: Counter({"a": 2})}


def test_set_break_handovers_count_pairs_against_chance_within_the_decade():
    """W-0139: closer of set one to opener of set two, chance kept within each decade."""
    from src.slots import set_break_handovers

    def show(date: str, one: list[str], two: list[str]) -> Show:
        rows = [Play(s, s, "Set 1", False) for s in one] + [Play(s, s, "Set 2", False) for s in two]
        return Show(date, 1, "V", "P", tuple(rows))

    shows = [
        show("1970-01-01", ["x", "a"], ["b", "y"]),
        show("1971-01-01", ["x", "a", "drums"], ["b"]),
        show("1972-01-01", ["c"], ["d"]),
        show("1980-01-01", ["a"], ["d"]),
        show("1980-02-01", ["a"], []),
    ]
    found = set_break_handovers(shows, frozenset({"drums"}))
    # 1970s: a closes 2 of 3, b opens 2 of 3, so chance gives 4/3; 1980s has no b.
    assert found[("a", "b")] == (2, pytest.approx(4 / 3))
    # a to d: 1970s 2*1/3, 1980s 1*1/1.
    assert found[("a", "d")] == (1, pytest.approx(2 / 3 + 1))
    assert len(found) == 3


def test_page_leads_are_data_read_from_the_views():
    """W-0097: a lead is [value, label] pairs taken from the view the page shows, with the names to
    link as a third part (W-0154)."""
    from src.leads import _lineup, _repertoire, _turnover

    songs = [
        {"name": "A", "shows": 5, "first": "1970-01-01", "last": "1980-01-01", "gap": None},
        {"name": "B", "shows": 1, "first": "1970-02-01", "last": "1970-02-01", "gap": None},
        {"name": "C", "shows": 3, "first": "1971-01-01", "last": "1995-07-09", "gap": None},
    ]
    views = {
        "repertoire": {"songs": songs},
        "lineup": {
            "stints": [
                ["X", "1965-01-01", "1995-01-01", 900],
                ["Y", "1970-01-01", "1972-01-01", 90],
            ],
            "changes": [1, 2],
        },
    }
    assert _repertoire(views) == [
        ["3", "songs"],
        ["A", "most played: 5 shows", [["song", "A"]]],
        ["1", "songs played at one show only"],
    ]
    # Songs still played in the last year are not counted as last plays.
    assert _turnover(views) == [
        ["1970", "most debuts: 2 songs", [["year", "1970"]]],
        ["1980", "most songs played for the last time (before 1995): 1", [["year", "1980"]]],
    ]
    assert _lineup(views)[2] == ["X", "longest stint: 900 shows, 1965 to 1995", [["person", "X"]]]
    # A tie for the longest stint names every holder.
    views["lineup"]["stints"].append(["W", "1966-01-01", "1994-01-01", 900])
    assert _lineup(views)[2] == [
        "W, X",
        "longest stint: 900 shows each, 1965 to 1995",
        [["person", "W"], ["person", "X"]],
    ]


def test_the_oddities_lead_names_the_show_the_page_lists_first():
    """The lead skips fragments, as the page's list does by default, and ranks by the era share."""
    from src.leads import _oddities

    def show(date: str, era: float, excess: float, songs: int) -> dict[str, object]:
        return {
            "date": date,
            "n": 1,
            "venue": "V",
            "era": era,
            "excess": excess,
            "songs": [0] * songs,
        }

    views = {
        "surprise": {
            "notes": {"full_setlist_min_songs": 8},
            "shows": [
                show("1975-03-23", 100, 9.0, 3),  # a fragment: the page hides it
                show("1969-06-27", 100, 2.0, 10),
                show("1970-01-01", 90, 5.0, 12),
            ],
        }
    }
    assert _oddities(views)[0][0] == "1969-06-27"


def test_a_placeholder_for_an_unidentified_song_counts_as_no_song():
    from src.showbook import Play, Show
    from src.site import unidentified

    show = Show(
        "1969-05-07",
        1,
        "V",
        "P",
        (
            Play("jb-1508", "unidentified-19690507-01", "Set 1", False, None),
            Play("jb-1", "Dark Star", "Set 1", False, None),
        ),
    )
    [out] = unidentified([show], "unidentified-")
    assert [(p.song, p.name) for p in out.plays] == [
        ("", "unidentified-19690507-01"),
        ("jb-1", "Dark Star"),
    ]
