"""The state of a show (W-0144): precedence first, then the other sources, then the city."""

from __future__ import annotations

from src.places import load_states, show_states
from src.showbook import Show


def _show(day: int, *places: str) -> Show:
    return Show(f"1970-01-{day:02d}", 1, "Hall", places[0], (), locations=frozenset(places))


def test_a_show_gets_the_state_its_sources_support_and_no_other():
    shows = [
        _show(1, "Kansas City, KS", "Kansas City, MO"),  # sources disagree: the chosen one
        _show(2, "Toronto", "Toronto, ON"),  # the chosen one has no code: another source's
        _show(3, "Hamilton", "Hamilton, ON"),
        _show(4, "Toronto"),  # a city a source places at another show
        _show(5, "Portland, OR"),
        _show(6, "Portland, ME"),
        _show(7, "Portland"),  # placed in two states elsewhere: not settled
        _show(8, "Toronto", "Toronto, CN"),  # CN is no state, and names somewhere: not guessed
        _show(9, "Paris", "Paris, France"),
    ]
    found = show_states(shows, load_states())
    assert {int(d[-2:]): code for (d, _), code in found.items()} == {
        1: "KS",
        2: "ON",
        3: "ON",
        4: "ON",
        5: "OR",
        6: "ME",
    }
