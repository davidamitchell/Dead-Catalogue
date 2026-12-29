"""Every show and song, read once for the resource pages (W-0142).

A song's figures are the ones its views use: its life from Repertoire's `song_lives`, over the
shows with a setlist.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import cached_property

from src.pages import page_href
from src.repertoire import SongLife, song_lives
from src.showbook import Show
from src.songpages import addresses


@dataclass(frozen=True)
class Catalogue:
    every: list[Show]
    """Every show held, in order, with or without a setlist."""
    shows: list[Show]
    """The shows with a setlist, in order: what every song figure is counted over."""
    lives: dict[str, SongLife]
    named: dict[str, str]
    """Each song's address on the site, by song id."""

    @classmethod
    def build(cls, every: list[Show], non_song: frozenset[str]) -> Catalogue:
        ordered = sorted(every, key=lambda s: (s.date, s.number))
        shows = [s for s in ordered if s.plays]
        lives = {life.song: life for life in song_lives(shows, non_song)}
        return cls(ordered, shows, lives, addresses(lives))

    @cached_property
    def setlists_per_year(self) -> dict[int, int]:
        return dict(Counter(s.year for s in self.shows))

    def song_href(self, song: str) -> str:
        return page_href("songs", self.named[song])

    def songs_at(self, show: Show) -> set[str]:
        """The songs played at a show, each once; segments and unmatched rows left out."""
        return {p.song for p in show.plays if p.song in self.lives}
