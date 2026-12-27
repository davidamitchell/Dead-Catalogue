"""Backlog-first check (W-0096): every commit names a backlog item, and work is done under a
started one.

Run on a pull request as `python -m src.backlog_check <base> <head>`. Commits are checked from
the one that added this check onward; earlier commits predate the rule.
"""

from __future__ import annotations

import re
import subprocess
import sys

ITEM = re.compile(r"\bW-(\d{4})\b")
STATUS = re.compile(r"^## W-(\d{4})\s*\n+status:\s*(\w+)", re.MULTILINE)
STARTED = {"active", "done"}
BACKLOG = "BACKLOG.md"
THIS_FILE = "src/backlog_check.py"


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def statuses(backlog_text: str) -> dict[str, str]:
    """Each item id in a backlog file, with its status."""
    return {f"W-{n}": s for n, s in STATUS.findall(backlog_text)}


def problem(message: str, changed: list[str], items: dict[str, str]) -> str | None:
    """Why a commit breaks the rule, or None when it keeps it."""
    named = [f"W-{n}" for n in ITEM.findall(message)]
    known = [w for w in named if w in items]
    if not known:
        return (
            "names no backlog item that exists in BACKLOG.md"
            if not named
            else (f"names {', '.join(named)}, which BACKLOG.md does not hold")
        )
    if all(path == BACKLOG for path in changed):
        return None
    if not any(items[w] in STARTED for w in known):
        listed = ", ".join(f"{w} ({items[w]})" for w in known)
        return f"changes work under {listed}; start the item (active) before working it"
    return None


def commits(base: str, head: str) -> list[str]:
    """Commits in base..head, oldest first, from the one that added this check.

    Merge commits are left out: each side of a merge is checked as its own commits, and a
    merge made by `git pull` brings in that work rather than adding its own.
    """
    shas = _git("rev-list", "--reverse", "--no-merges", f"{base}..{head}").split()
    added = _git(
        "log", "--diff-filter=A", "--format=%H", f"{base}..{head}", "--", THIS_FILE
    ).split()
    if added:
        shas = shas[shas.index(added[-1]) :]
    return shas


def check(base: str, head: str) -> list[str]:
    failures = []
    for sha in commits(base, head):
        message = _git("log", "-1", "--format=%B", sha)
        changed = _git("diff-tree", "--no-commit-id", "--name-only", "-r", "-m", sha).split()
        try:
            items = statuses(_git("show", f"{sha}:{BACKLOG}"))
        except subprocess.CalledProcessError:
            items = {}
        why = problem(message, changed, items)
        if why:
            failures.append(f"{sha[:7]} {message.splitlines()[0] if message else ''}: {why}")
    return failures


def main(argv: list[str]) -> int:
    failures = check(argv[0], argv[1])
    for line in failures:
        print(line)
    if failures:
        print(
            f"\n{len(failures)} commit(s) break the backlog-first rule (W-0096). "
            "Name a backlog item in each commit message, and start it before working it."
        )
        return 1
    print("Every commit names a backlog item, and work is under a started one.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
