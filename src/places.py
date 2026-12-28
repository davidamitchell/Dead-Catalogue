"""The state or province of a show, read from its location strings (W-0144).

1. The code that ends the location precedence chose (ADR-0020), which settles sources that
   disagree.
2. Otherwise the one code its other sources give.
3. Otherwise, when every source names only a city, the one code any source gives that city
   at other shows.

A show with none of these has no state recorded: most were outside North America.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import yaml

from src.config import ConfigError
from src.markup import Html, join, tag
from src.pages import page_href, slug
from src.showbook import Show

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config" / "places.yaml"
ENDING = re.compile(r"^(.*?),\s*([A-Z]{2})$")


def load_states(path: Path = DEFAULT_PATH) -> dict[str, str]:
    """State and province names by code."""
    raw: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
    states = raw.get("states") if isinstance(raw, dict) else None
    if not isinstance(states, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in states.items()
    ):
        raise ConfigError(f"{path}: expected 'states' as text codes and names")
    return states


def show_states(every: Sequence[Show], names: Mapping[str, str]) -> dict[tuple[str, int], str]:
    """The code of each show whose state is recorded, by show."""

    def read(place: str) -> tuple[str, str] | None:
        found = ENDING.match(place.strip())
        return (found[1], found[2]) if found and found[2] in names else None

    of_city: dict[str, set[str]] = {}
    for show in every:
        for city, code in filter(None, map(read, show.locations)):
            of_city.setdefault(city, set()).add(code)
    out: dict[tuple[str, int], str] = {}
    for show in every:
        chosen = read(show.location)
        others = {place[1] for x in show.locations if (place := read(x))}
        if chosen:
            codes = {chosen[1]}
        elif others:
            codes = others
        elif all("," not in place for place in show.locations):
            codes = set().union(*(of_city.get(place, set()) for place in show.locations))
        else:
            codes = set()
        if len(codes) == 1:
            out[show.key] = codes.pop()
    return out


def place(location: str, names: Mapping[str, str]) -> Html:
    """A location as recorded, its state's code linked to the state's page."""
    found = ENDING.match(location.strip())
    if not found or found[2] not in names:
        return tag("span", location, class_="venue") if location else join()
    name = names[found[2]]
    code = tag("abbr", found[2], title=name)
    return join(f"{found[1]}, ", tag("a", code, href=page_href("states", slug(name))))
