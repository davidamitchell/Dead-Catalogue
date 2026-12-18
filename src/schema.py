"""The store's schema: tables, their DDL, and the migration of older databases.

Schema v2 (W-0020, ADR-0012) adds acts, songs with aliases, per-source setlist
versions with their performances, a run table, and unattached records.

Schema v4 (ADR-0026): an event is identified by its date and its show number of the
day, and by nothing else. The stored random id and the lookup table of v3 are dropped.

Schema v5 (ADR-0027): the catalogue holds shows only. The recording tables are dropped.

Schema v6 (ADR-0028): setlist variants, derived from the per-source setlists. A variant is one
distinct material setlist of a show: its songs in order. Set labels and segues are not material.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    source_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS events (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL CHECK (show_number >= 1),
    act_id TEXT NOT NULL DEFAULT 'grateful_dead',
    PRIMARY KEY (show_date, show_number)
);

CREATE TABLE IF NOT EXISTS facts (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL,
    field TEXT NOT NULL,
    value TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources (source_id),
    source_ref TEXT NOT NULL,
    PRIMARY KEY (show_date, show_number, field, source_id, value, source_ref),
    FOREIGN KEY (show_date, show_number) REFERENCES events (show_date, show_number)
);

CREATE TABLE IF NOT EXISTS conflicts (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL,
    field TEXT NOT NULL,
    value_a TEXT NOT NULL,
    source_a TEXT NOT NULL,
    value_b TEXT NOT NULL,
    source_b TEXT NOT NULL,
    PRIMARY KEY (show_date, show_number, field, value_a, source_a, value_b, source_b)
);

CREATE TABLE IF NOT EXISTS acts (
    act_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS songs (
    song_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS song_aliases (
    alias TEXT NOT NULL,
    source_id TEXT NOT NULL,
    song_id TEXT NOT NULL REFERENCES songs (song_id),
    PRIMARY KEY (alias, source_id)
);

CREATE TABLE IF NOT EXISTS setlist_versions (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources (source_id),
    source_ref TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    PRIMARY KEY (show_date, show_number, source_id, source_ref, content_hash),
    FOREIGN KEY (show_date, show_number) REFERENCES events (show_date, show_number)
);

CREATE TABLE IF NOT EXISTS performances (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL,
    source_id TEXT NOT NULL,
    source_ref TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 1),
    set_label TEXT NOT NULL,
    song_raw TEXT NOT NULL,
    song_id TEXT REFERENCES songs (song_id),
    source_song_ref TEXT NOT NULL,
    segue INTEGER NOT NULL CHECK (segue IN (0, 1)),
    PRIMARY KEY (show_date, show_number, source_id, source_ref, content_hash, position),
    FOREIGN KEY (show_date, show_number, source_id, source_ref, content_hash)
        REFERENCES setlist_versions (show_date, show_number, source_id, source_ref, content_hash)
);

CREATE TABLE IF NOT EXISTS setlist_variants (
    show_date TEXT NOT NULL,
    show_number INTEGER NOT NULL,
    variant_id TEXT NOT NULL,
    PRIMARY KEY (variant_id)
);

CREATE TABLE IF NOT EXISTS variant_songs (
    variant_id TEXT NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 1),
    song TEXT NOT NULL,
    PRIMARY KEY (variant_id, position)
);

CREATE TABLE IF NOT EXISTS variant_sources (
    variant_id TEXT NOT NULL,
    source_id TEXT NOT NULL,
    source_ref TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    PRIMARY KEY (variant_id, source_id, source_ref, content_hash)
);

CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT NOT NULL,
    started_at TEXT NOT NULL,
    finished_at TEXT NOT NULL,
    status TEXT NOT NULL,
    note TEXT NOT NULL,
    PRIMARY KEY (run_id, started_at, finished_at, status, note)
);

CREATE TABLE IF NOT EXISTS unattached (
    source_id TEXT NOT NULL REFERENCES sources (source_id),
    source_ref TEXT NOT NULL,
    show_date TEXT NOT NULL,
    reason TEXT NOT NULL,
    PRIMARY KEY (source_id, source_ref, show_date, reason)
);
"""

SCHEMA_VERSION = 6
DEFAULT_ACT = "grateful_dead"

TABLES = (
    "sources",
    "acts",
    "events",
    "facts",
    "conflicts",
    "songs",
    "song_aliases",
    "setlist_versions",
    "performances",
    "setlist_variants",
    "variant_songs",
    "variant_sources",
    "runs",
    "unattached",
)

# Named groups of tables. Code that acts on every table of a kind uses the group, so a new
# table is added to its group here and nowhere else.

# A source's record of one show: keyed by (show_date, show_number) and naming the source in
# `source_id`. Parents come before children (setlist_versions before performances).
SHOW_RECORD_TABLES = ("facts", "setlist_versions", "performances")
# A source's own records: of a show, or of one it could not attach to a show.
SOURCE_RECORD_TABLES = (*SHOW_RECORD_TABLES, "unattached")
# Derived from the records of a show and keyed by it; src/derive.py rebuilds them.
DERIVED_SHOW_TABLES = ("conflicts", "setlist_variants")
# Every table keyed by (show_date, show_number).
SHOW_KEYED_TABLES = ("events", *SHOW_RECORD_TABLES, *DERIVED_SHOW_TABLES)

# Event fields that have one true value, so two values are a conflict. Other
# fields (personnel, tags) are sets and never conflict. This list moves to the
# YAML configuration with the precedence rules (W-0021).
SINGLE_VALUED_FIELDS = ("venue", "city", "location", "show_label")

# Tables and columns of earlier schemas that no longer exist (ADR-0026, ADR-0027). A database is
# migrated by dropping them, and their values in exported files are not read back.
RETIRED_TABLES = ("event_lookup", "recordings", "recording_facts")
RETIRED_COLUMNS = {"events": ("event_id",)}


def connect(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    _migrate(conn)
    return conn


def _migrate(conn: sqlite3.Connection) -> None:
    """Bring an older database up to date. Rows are kept; retired columns and tables go."""
    columns = {row[1] for row in conn.execute("PRAGMA table_info(events)")}
    if "act_id" not in columns:
        conn.execute(f"ALTER TABLE events ADD COLUMN act_id TEXT NOT NULL DEFAULT '{DEFAULT_ACT}'")
    for table in RETIRED_TABLES:
        conn.execute(f"DROP TABLE IF EXISTS {table}")
    conn.execute("DROP INDEX IF EXISTS events_event_id")
    for table, retired in RETIRED_COLUMNS.items():
        present = {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
        for column in retired:
            if column in present:
                conn.execute(f"ALTER TABLE {table} DROP COLUMN {column}")
    conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
