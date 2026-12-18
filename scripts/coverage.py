"""Print coverage of data/ against the published totals as JSON."""

from __future__ import annotations

import json

from src.coverage import coverage, load_reference
from src.export import import_all
from src.precedence import load_precedence
from src.registry import configured_song_identity
from src.schema import connect

conn = connect(":memory:")
import_all(conn, "data", configured_song_identity())
order = load_precedence().fields.get("setlist", [])
print(json.dumps(coverage(conn, load_reference(), order), indent=2))
