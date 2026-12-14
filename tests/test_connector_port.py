"""The connector port: the core runs configured connectors and never names a source."""

from __future__ import annotations

import ast
import re
import sys
import textwrap
from pathlib import Path

import pytest

from src import config as cfg
from src.connector import Batch, Period, ReadContext, ShowRef, Stored
from src.matching import build_assigner
from src.pipeline import build_month
from src.registry import load_sources, make_connectors

SRC = Path(__file__).parent.parent / "src"

ACT_NAMES = {"grateful_dead": "Grateful Dead"}


class FakeShows:
    source_id = "fake_shows"
    kind = "shows"

    def __init__(self) -> None:
        self.saw: ReadContext | None = None

    def new_dates(self, period: Period, ctx: ReadContext) -> set[str] | None:
        return set()

    def read(self, period: Period, ctx: ReadContext) -> Batch:
        self.saw = ctx
        ref = ShowRef("fake_shows", "1970-02-14", 1, "Grateful Dead", "", ("rec-1",))
        data = {
            "sources": [{"source_id": "fake_shows", "name": "Fake"}],
            "events": [{"show_date": "1970-02-14", "show_number": 1}],
        }
        return Batch(data=data, shows=[ref], skipped=[("x", "reason")])


class FakeRecordings:
    source_id = "fake_recs"
    kind = "recordings"

    def __init__(self, dates: set[str] | None) -> None:
        self.dates = dates
        self.saw: ReadContext | None = None

    def new_dates(self, period: Period, ctx: ReadContext) -> set[str] | None:
        return self.dates

    def read(self, period: Period, ctx: ReadContext) -> Batch:
        self.saw = ctx
        decision = build_assigner(ctx.shows, "1970-02-14")("rec-1")
        data = {
            "sources": [{"source_id": "fake_recs", "name": "Fake"}],
            "recordings": [
                {
                    "show_date": "1970-02-14",
                    "show_number": decision.show_numbers[0],
                    "source_id": "fake_recs",
                    "recording_id": "rec-1",
                    "source_ref": "r",
                }
            ],
        }
        return Batch(data=data)


def _run(connectors, stored: Stored | None = None):
    return build_month(None, cfg.load(), connectors, 1970, 2, stored or Stored())  # type: ignore[arg-type]


def test_shows_connectors_run_before_recordings_whatever_the_configured_order():
    shows, recs = FakeShows(), FakeRecordings({"1970-02-14"})
    data, skipped = _run([recs, shows])
    assert [s.source_id for s in recs.saw.shows] == ["fake_shows"]
    assert data["recordings"][0]["show_number"] == 1
    assert skipped == [("x", "reason")]


def test_batches_are_merged_with_the_configured_acts():
    data, _ = _run([FakeShows()])
    assert data["events"] == [{"show_date": "1970-02-14", "show_number": 1}]
    assert data["acts"] == [{"act_id": "grateful_dead", "name": "Grateful Dead"}]


def test_a_shows_connector_is_told_which_dates_need_recordings_attached():
    shows = FakeShows()
    _run([shows, FakeRecordings({"1970-02-14"})])
    assert shows.saw.attach_dates == frozenset({"1970-02-14"})


def test_attach_dates_are_unknown_when_a_recordings_connector_cannot_say():
    shows = FakeShows()
    _run([shows, FakeRecordings(None)])
    assert shows.saw.attach_dates is None


def test_attach_dates_are_empty_when_no_recordings_connector_is_configured():
    shows = FakeShows()
    _run([shows])
    assert shows.saw.attach_dates == frozenset()


def test_a_connector_is_given_what_is_already_stored():
    shows = FakeShows()
    stored = Stored(pages={"fake_shows": {("1970-02-14", 1)}}, recordings={"fake_recs": {"a"}})
    _run([shows], stored)
    assert shows.saw.stored is stored


def _sources_file(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "sources.yaml"
    path.write_text(textwrap.dedent(body))
    return path


def _plugin(tmp_path: Path, monkeypatch, body: str) -> None:
    sys.modules.pop("plug", None)
    (tmp_path / "plug.py").write_text(textwrap.dedent(body))
    monkeypatch.syspath_prepend(str(tmp_path))


PLUGIN = """
    from src.config import ConfigError

    class C:
        kind = "shows"
        def __init__(self, source_id, options):
            self.source_id, self.options = source_id, options

    def create(source_id, reader, options, act_names):
        if reader != "remote":
            raise ConfigError(f"{source_id}: no {reader} reader")
        return C(source_id, options)
"""


def test_connectors_are_built_from_configuration_in_listed_order(tmp_path, monkeypatch):
    _plugin(tmp_path, monkeypatch, PLUGIN)
    path = _sources_file(
        tmp_path,
        """
        sources:
          - {id: b, factory: "plug:create", reader: remote, options: {k: 1}}
          - {id: a, factory: "plug:create"}
        """,
    )
    made = make_connectors(load_sources(path), ACT_NAMES)
    assert [c.source_id for c in made] == ["b", "a"]
    assert made[0].options == {"k": 1}
    assert load_sources(path)[1].reader == "remote"


def test_switching_a_source_between_readers_is_a_configuration_change(tmp_path, monkeypatch):
    _plugin(tmp_path, monkeypatch, PLUGIN)
    path = _sources_file(tmp_path, "sources:\n  - {id: a, factory: 'plug:create', reader: local}\n")
    with pytest.raises(cfg.ConfigError, match="no local reader"):
        make_connectors(load_sources(path), ACT_NAMES)


@pytest.mark.parametrize(
    "body",
    [
        "sources: []",
        "nothing: 1",
        "sources: [{id: a}]",
        "sources: [{id: a, factory: nocolon}]",
        "sources: [{id: a, factory: 'plug:create', reader: sideways}]",
        "sources: [{id: a, factory: 'plug:create'}, {id: a, factory: 'plug:create'}]",
    ],
)
def test_bad_source_configuration_is_rejected(tmp_path, body):
    with pytest.raises(cfg.ConfigError):
        load_sources(_sources_file(tmp_path, body))


def test_a_factory_that_cannot_be_imported_is_a_configuration_error(tmp_path):
    path = _sources_file(tmp_path, "sources: [{id: a, factory: 'no_such_module:create'}]")
    with pytest.raises(cfg.ConfigError, match="no_such_module"):
        make_connectors(load_sources(path), ACT_NAMES)


def test_the_committed_sources_file_builds_every_connector():
    made = make_connectors(load_sources(), ACT_NAMES)
    assert {c.source_id for c in made} >= {"jerrybase", "deadlists"}


def test_core_modules_do_not_import_a_source_module():
    core = list(SRC.glob("*.py"))
    assert core
    for path in core:
        for node in ast.walk(ast.parse(path.read_text())):
            names = []
            if isinstance(node, ast.ImportFrom):
                names = [node.module or ""] + [f"{node.module}.{a.name}" for a in node.names]
            elif isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            assert not [n for n in names if n.startswith("src.sources")], path.name


CONFIG = SRC.parent / "config"
# Configuration that names sources on purpose: the registry lists them, and the precedence
# table ranks them by id. No other core configuration may name one.
NAMES_SOURCES = {"sources.yaml", "precedence.yaml"}
# The scans below find a source by its id, module name, web host and URL path prefixes. They do
# not look for identifier formats (regex bodies, query keys) or for a source described in prose.
WORD = r"[A-Za-z0-9_]"


def _source_names() -> set[str]:
    """Every name that identifies a source: its id, its module name and its web hosts."""
    names = {p.stem for p in (SRC / "sources").glob("*.py") if p.stem != "__init__"}
    names |= {s.id for s in load_sources()}
    for path in (SRC / "sources").glob("*.py"):
        for host in re.findall(r"https?://(?:www\.)?([A-Za-z0-9.-]+\.[a-z]{2,})", path.read_text()):
            names.add(host)
    return names


def _mentions(text: str, names: set[str]) -> set[str]:
    return {
        n
        for n in names
        if re.search(rf"(?<!{WORD}){re.escape(n)}(?!{WORD})", text, flags=re.IGNORECASE)
    }


PATH_PREFIX = re.compile(r"/[A-Za-z_]{3,}/")


def _source_paths() -> set[str]:
    """The URL path prefixes a connector writes in its string constants, such as "/songs/".

    Only paths between two slashes are taken; query keys and bare words are not.
    """
    found: set[str] = set()
    for path in (SRC / "sources").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                found |= set(PATH_PREFIX.findall(node.value))
    return found


def test_the_path_prefixes_a_source_writes_are_found():
    assert {"/songs/", "/events/", "/metadata/"} <= _source_paths()


def test_core_modules_and_configuration_hold_no_source_url_path():
    paths = _source_paths()
    core = list(SRC.glob("*.py")) + [
        p for p in CONFIG.glob("*.yaml") if p.name not in NAMES_SOURCES
    ]
    found = {p.name: {x for x in paths if x in p.read_text()} for p in core}
    assert {k: v for k, v in found.items() if v} == {}


def test_the_names_a_source_goes_by_are_found():
    names = _source_names()
    assert {"jerrybase", "deadlists", "archive_org", "jerrybase.com", "deadlists.com"} <= names


def test_the_scan_finds_an_id_a_host_and_nothing_in_a_longer_word():
    names = {"jerrybase", "jerrybase.com", "etree"}
    assert _mentions("see https://www.JerryBase.com/x", names) == {"jerrybase.com", "jerrybase"}
    assert _mentions("a street tree", names) == set()
    assert _mentions("my_jerrybase_id", names) == set()


def test_core_modules_name_no_source():
    names = _source_names()
    core = list(SRC.glob("*.py"))
    assert core
    found = {p.name: _mentions(p.read_text(), names) for p in core}
    assert {k: v for k, v in found.items() if v} == {}


def test_core_configuration_names_no_source():
    names = _source_names()
    files = [p for p in CONFIG.glob("*.yaml") if p.name not in NAMES_SOURCES]
    assert files
    found = {p.name: _mentions(p.read_text(), names) for p in files}
    assert {k: v for k, v in found.items() if v} == {}


def test_a_connector_is_given_no_core_configuration():
    assert "config" not in ReadContext.__dataclass_fields__


def _shows(*specs):
    return [ShowRef("s", d, n, "Grateful Dead", label, tuple(ids)) for d, n, label, ids in specs]


def test_a_recording_linked_by_a_show_goes_to_every_show_that_links_it():
    shows = _shows(("1970-02-14", 1, "Early", ["a"]), ("1970-02-14", 2, "Late", ["a"]))
    decision = build_assigner(shows, "1970-02-14")("a")
    assert decision.show_numbers == [1, 2] and decision.method == "linked by s"


def test_a_recording_on_a_date_with_one_show_goes_to_it():
    decision = build_assigner(_shows(("1977-05-08", 1, "", [])), "1977-05-08")("x")
    assert decision.show_numbers == [1] and decision.method == "only event on the date"


def test_a_label_word_in_the_identifier_picks_one_of_two_shows():
    shows = _shows(("1970-02-14", 1, "Early", []), ("1970-02-14", 2, "Late", []))
    decision = build_assigner(shows, "1970-02-14")("gd70.late.sbd")
    assert decision.show_numbers == [2] and decision.method == "label late in identifier"


def test_an_unclear_recording_is_undecided():
    shows = _shows(("1970-02-14", 1, "Early", []), ("1970-02-14", 2, "Late", []))
    assert build_assigner(shows, "1970-02-14")("gd70.sbd").show_numbers == []


FLAKY = """
    from src.connector import Batch
    from src.fetch import FetchError

    class C:
        kind = "shows"
        def __init__(self, source_id):
            self.source_id = source_id
        def new_dates(self, period, ctx):
            return set()
        def read(self, period, ctx):
            raise FetchError("blocked", 403)

    def create(source_id, reader, options, act_names):
        return C(source_id)
"""

PERIOD = Period(1985, 7)


def _read(connector):
    return connector.read(PERIOD, ReadContext(None, Stored()))


def test_a_disabled_source_is_not_built(tmp_path, monkeypatch):
    _plugin(tmp_path, monkeypatch, FLAKY)
    path = _sources_file(
        tmp_path,
        """
        sources:
          - {id: a, factory: "plug:create", enabled: false}
          - {id: b, factory: "plug:create"}
        """,
    )
    assert [c.source_id for c in make_connectors(load_sources(path), ACT_NAMES)] == ["b"]


def test_a_source_set_to_skip_reports_the_failure_and_the_month_goes_on(tmp_path, monkeypatch):
    _plugin(tmp_path, monkeypatch, FLAKY)
    path = _sources_file(tmp_path, "sources: [{id: a, factory: 'plug:create', on_error: skip}]")
    [made] = make_connectors(load_sources(path), ACT_NAMES)
    batch = _read(made)
    assert batch.data == {}
    assert batch.skipped == [("1985-07", "incomplete: a skipped after blocked")]


def test_a_source_set_to_fail_still_raises(tmp_path, monkeypatch):
    from src.fetch import FetchError

    _plugin(tmp_path, monkeypatch, FLAKY)
    path = _sources_file(tmp_path, "sources: [{id: a, factory: 'plug:create'}]")
    [made] = make_connectors(load_sources(path), ACT_NAMES)
    with pytest.raises(FetchError):
        _read(made)


def test_months_outside_a_sources_years_are_not_requested(tmp_path, monkeypatch):
    _plugin(tmp_path, monkeypatch, FLAKY)
    path = _sources_file(
        tmp_path, "sources: [{id: a, factory: 'plug:create', years: [1965, 1984]}]"
    )
    [made] = make_connectors(load_sources(path), ACT_NAMES)
    batch = _read(made)  # 1985 is past the range, so the raising connector is never called
    assert batch.data == {}
    assert made.new_dates(PERIOD, ReadContext(None, Stored())) == set()


@pytest.mark.parametrize(
    "extra",
    [
        "enabled: maybe",
        "on_error: ignore",
        "years: [1990, 1980]",
        "years: 1977",
        "recheck_weeks: 0",
    ],
)
def test_bad_per_source_settings_are_rejected(tmp_path, extra):
    with pytest.raises(cfg.ConfigError):
        load_sources(_sources_file(tmp_path, f"sources: [{{id: a, factory: 'p:c', {extra}}}]"))


LAYOUT_CHANGED = FLAKY.replace(
    "from src.fetch import FetchError", "from src.connector import LayoutError"
).replace('raise FetchError("blocked", 403)', 'raise LayoutError("a: page layout changed")')


def test_a_source_set_to_skip_skips_the_month_on_a_layout_error_and_others_load(
    tmp_path, monkeypatch
):
    _plugin(tmp_path, monkeypatch, LAYOUT_CHANGED)
    path = _sources_file(tmp_path, "sources: [{id: a, factory: 'plug:create', on_error: skip}]")
    [made] = make_connectors(load_sources(path), ACT_NAMES)
    batch = _read(made)
    assert batch.data == {}
    assert batch.skipped == [("1985-07", "incomplete: a skipped after a: page layout changed")]


def test_a_source_set_to_fail_raises_the_layout_error(tmp_path, monkeypatch):
    from src.connector import LayoutError

    _plugin(tmp_path, monkeypatch, LAYOUT_CHANGED)
    path = _sources_file(tmp_path, "sources: [{id: a, factory: 'plug:create'}]")
    [made] = make_connectors(load_sources(path), ACT_NAMES)
    with pytest.raises(LayoutError):
        _read(made)


def _imports(path):
    found = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom):
            found |= {node.module or ""} | {f"{node.module}.{a.name}" for a in node.names}
        elif isinstance(node, ast.Import):
            found |= {a.name for a in node.names}
    return found


def test_the_store_does_not_import_the_composition_root():
    for name in ("schema.py", "validate.py", "load.py", "derive.py", "songs.py"):
        assert "src.registry" not in _imports(SRC / name), name
