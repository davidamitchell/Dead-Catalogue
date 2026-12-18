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
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from src.fetch import Fetcher

# (source id, that source's song reference) -> the catalogue's song id, or None when the
# source's reference does not name a song. A connector module offers the source's half as
# `song_identity(ref)`; the core stores and resolves the id and never reads the reference.
SongIdentity = Callable[[str, str], str | None]


# catalogue act id -> the act's name; the composition root hands this to every connector factory
# so a connector can name an act the way the catalogue does
ActNames = Mapping[str, str]
NO_ACT_NAMES: ActNames = MappingProxyType({})

# a skip reason starting with this means a source gave nothing for the month
INCOMPLETE = "incomplete"


class NumberingChangedError(Exception):
    """A stored page's show of the day is no longer the one the source now gives.

    It happens when a show played earlier the same day is found later (ADR-0026 NEG-001).
    Loading on would file one show's data under another's number, so the connector stops
    the month instead; the stored rows of that date must be renumbered first.
    """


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
    """One show as a connector saw it, in terms every connector can use."""

    source_id: str
    show_date: str
    show_number: int
    act_name: str


@dataclass(frozen=True)
class Stored:
    """What the catalogue already holds, so a connector can skip requests."""

    # pages not due for a recheck, by (date, show number)
    pages: Mapping[str, frozenset[tuple[str, int]] | set[tuple[str, int]]] = field(
        default_factory=dict
    )
    # every stored page reference and the (date, show number) it is stored under
    numbers: Mapping[str, Mapping[str, tuple[str, int]]] = field(default_factory=dict)

    def held(self, source_id: str) -> frozenset[tuple[str, int]] | set[tuple[str, int]]:
        return self.pages.get(source_id, frozenset())

    def stored_as(self, source_id: str, ref: str) -> tuple[str, int] | None:
        return self.numbers.get(source_id, {}).get(ref)


@dataclass(frozen=True)
class ReadContext:
    fetcher: Fetcher
    stored: Stored
    # shows already read this month by the connectors configured before this one
    shows: list[ShowRef] = field(default_factory=list)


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

    def read(self, period: Period, ctx: ReadContext) -> Batch:
        """Fetch and parse one month into dataset rows. All source knowledge stays here."""
        ...


# A connector module: besides the factory that config/sources.yaml names, a module may define
# the names declared below. The registry reads a connector module through these declarations
# and no other way.

# A source's half of a SongIdentity: its own song reference -> the catalogue's song id, or None.
SourceSongIdentity = Callable[[str], str | None]


@dataclass(frozen=True)
class ModuleOffer[T]:
    """A name a connector module may define, and the type of what it holds there."""

    name: str

    def read(self, module: object) -> T | None:
        """The module's value for this name, or None when the module does not define it."""
        value: T | None = getattr(module, self.name, None)
        return value


# The source has no show number: how its records on a date with several shows are reported.
MULTI_SHOW_RULE_OFFER: ModuleOffer[DateLevelRule] = ModuleOffer("MULTI_SHOW_RULE")
# The source names songs by a reference of its own: `song_identity(ref)`.
SONG_IDENTITY_OFFER: ModuleOffer[SourceSongIdentity] = ModuleOffer("song_identity")
