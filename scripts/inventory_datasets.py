"""Inventory every pinned dataset as delivered (read-only).

Piece A of the source-to-source discovery (W-0040, W-0043). For each file listed in
Claude-investigation/data/datasets.tsv it reports the format and the structure: CSV
headers, SQLite tables and columns, JSON shape. Nothing is compared or conformed here.

Run: python -m scripts.inventory_datasets > build/dataset_inventory.md
"""

from __future__ import annotations

import csv
import fnmatch
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "Claude-investigation" / "data"
csv.field_size_limit(sys.maxsize)


def dataset_files() -> list[tuple[str, Path, str]]:
    out: list[tuple[str, Path, str]] = []
    for line in (ROOT / "datasets.tsv").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        repo, glob, role = line.split("\t")[:3]
        base = ROOT / repo.replace("/", "__")
        for p in sorted(base.rglob("*")):
            if p.is_file() and fnmatch.fnmatch(
                p.relative_to(base).as_posix().lower(), glob.lower()
            ):
                out.append((repo, p, role))
    return out


def describe_csv(p: Path) -> str:
    with p.open(newline="", encoding="utf-8", errors="replace") as f:
        rows = list(csv.reader(f))
    head = rows[0] if rows else []
    return f"CSV, {max(len(rows) - 1, 0)} rows, columns: {', '.join(head[:20])}"


def describe_sqlite(p: Path) -> str:
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    parts = []
    for (name,) in con.execute("select name from sqlite_master where type='table' order by 1"):
        cols = [c[1] for c in con.execute(f'pragma table_info("{name}")')]
        n = con.execute(f'select count(*) from "{name}"').fetchone()[0]
        parts.append(f"{name}({n} rows: {', '.join(cols[:12])})")
    con.close()
    return "SQLite: " + "; ".join(parts)


def shape(x: object, depth: int = 0) -> str:
    if isinstance(x, dict):
        keys = list(x)[:12]
        if depth >= 2:
            return f"object{{{', '.join(map(str, keys))}}}"
        return "object{" + ", ".join(f"{k}: {shape(x[k], depth + 1)}" for k in keys) + "}"
    if isinstance(x, list):
        return f"list[{len(x)}] of " + (shape(x[0], depth + 1) if x else "empty")
    return type(x).__name__


def describe_json(p: Path) -> str:
    return "JSON " + shape(json.loads(p.read_text(encoding="utf-8", errors="replace")))


def describe(p: Path) -> str:
    suffix = p.suffix.lower()
    try:
        if suffix == ".csv":
            return describe_csv(p)
        if suffix in (".db", ".sqlite"):
            return describe_sqlite(p)
        if suffix == ".json":
            return describe_json(p)
        if suffix in (".yaml", ".yml"):
            return "YAML (one file per year)"
        text = p.read_text(encoding="utf-8", errors="replace")
        return f"{suffix or 'text'}, {len(text.splitlines())} lines, first line: {text[:100]!r}"
    except Exception as e:  # noqa: BLE001 - report and continue
        return f"UNREADABLE: {type(e).__name__}: {e}"


def main() -> None:
    print("# Dataset inventory (as delivered)\n")
    seen_yaml: set[str] = set()
    for repo, p, role in dataset_files():
        if p.suffix.lower() in (".yaml", ".yml"):
            if repo in seen_yaml:
                continue
            seen_yaml.add(repo)
        print(f"## {repo} / {p.name}\n\nRole: {role}. Size: {p.stat().st_size:,} bytes.\n")
        print(describe(p) + "\n")


if __name__ == "__main__":
    main()
