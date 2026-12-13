"""The connector port (ADR-0019).

The core owns this contract. A connector module implements it and is chosen in
`config/sources.yaml`; the core never imports a connector. Everything a source
needs in order to be understood (names, numbering, page layouts) stays inside
its connector, which hands back only the common shapes defined here.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, Literal, Protocol

if TYPE_CHECKING:
    from src.fetch import Fetcher

Kind = Literal["shows", "recordings"]

# (source id, that source's song reference) -> the catalogue's song id, or None when the
# source's reference does not name a song. A connector module offers the source's half as
# `song_identity(ref)`; the core stores and resolves the id and never reads the reference.
SongIdentity = Callable[[str, str], str | None]


def no_song_identity(source_id: str, ref: str) -> str | None:
    """A SongIdentity for a catalogue in which no source claims a song by its own reference."""
    return None


# catalogue act id -> the act's name; the composition root hands this to every connector factory
# so a connector can name an act the way the catalogue does
ActNames = Mapping[str, str]
NO_ACT_NAMES: ActNames = MappingProxyType({})

# a skip reason starting with this means a source gave nothing for the month
INCOMPLETE = "incomplete"


class LayoutError(Exception):
    """Input no longer has the structure its source is documented to deliver.

    A connector raises this from its check step instead of returning nothing, so a
    redesigned page or a changed file never loads as empty or wrong rows (ADR-0003).
    A valid page that holds no shows is not a layout error.
    """


@dataclass(frozen=True)
class Period:
    year: int
    month: int

    @property
    def prefix(self) -> str:
        return f"{self.year:04d}-{self.month:02d}"


@dataclass(frozen=True)
class ShowRef:
    """One show as a shows connector saw it, in terms every connector can use."""

    source_id: str
    show_date: str
    show_number: int
    act_name: str
    label: str
    recording_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class Stored:
    """What the catalogue already holds, so a connector can skip requests."""

    pages: Mapping[str, frozenset[tuple[str, int]] | set[tuple[str, int]]] = field(
        default_factory=dict
    )
    recordings: Mapping[str, frozenset[str] | set[str]] = field(default_factory=dict)

    def held(self, source_id: str) -> frozenset[tuple[str, int]] | set[tuple[str, int]]:
        return self.pages.get(source_id, frozenset())

    def recordings_of(self, source_id: str) -> frozenset[str] | set[str]:
        return self.recordings.get(source_id, frozenset())


@dataclass(frozen=True)
class ReadContext:
    fetcher: Fetcher
    stored: Stored
    # shows already read this month: earlier shows connectors for a shows connector,
    # all of them for a recordings connector
    shows: list[ShowRef] = field(default_factory=list)
    # dates on which a recordings connector has something new to attach; None = unknown
    attach_dates: frozenset[str] | None = None


@dataclass
class Batch:
    data: dict[str, Any]
    shows: list[ShowRef] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)


@dataclass(frozen=True)
class DateLevelRule:
    """How a source that has no show number treats a date with several shows.

    Such a source cannot say which show a record belongs to, so on those dates its
    records are not attached: each is reported as unattached with `reason`, under the
    reference `ref_for(date)`. A connector that has this limit publishes one rule and
    uses it itself, so the stored data can be held to the same rule.
    """

    reason: str
    ref_for: Callable[[str], str]


class Connector(Protocol):
    source_id: str
    kind: Kind

    def new_dates(self, period: Period, ctx: ReadContext) -> set[str] | None:
        """Recordings connectors: dates with something not yet stored, or None if unknown.
        Shows connectors have nothing to report and return an empty set."""
        ...

    def read(self, period: Period, ctx: ReadContext) -> Batch:
        """Fetch and parse one month into dataset rows. All source knowledge stays here."""
        ...
