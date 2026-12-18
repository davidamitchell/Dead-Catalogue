"""Commit a run leg's exports onto the branch the run started from, and push.

Usage: publish.py SRC_DIR MESSAGE

A data refresh needs no pull request: the commit goes on the branch that was
checked out (main, a work branch, whatever the run was started from). Each attempt starts from the branch as it is on the remote and copies the leg's
files over it, so a branch that moved never causes a conflict; a failed push is retried.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

PUSH_ATTEMPTS = 4
# GitHub warns about a file over 50 MiB and rejects one over 100 MiB. Refusing at the
# warning line leaves room to split a table before a push is ever rejected.
MAX_FILE_BYTES = 50 * 1024 * 1024


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=repo, check=check, capture_output=True, text=True)


def publish(repo: Path, src: Path, message: str) -> bool:
    """Returns True when a commit was pushed."""
    branch = _git(repo, "branch", "--show-current").stdout.strip()
    if not branch:
        raise ValueError("no branch is checked out")
    if not src.is_dir() or not any(src.iterdir()):
        return False
    too_big = [p.name for p in src.glob("*.csv") if p.stat().st_size > MAX_FILE_BYTES]
    if too_big:
        raise ValueError(f"over {MAX_FILE_BYTES} bytes, split before publishing: {too_big}")
    unpushed = False
    for attempt in range(PUSH_ATTEMPTS):
        # Start from the branch as it is now and lay this leg's exports on top. The exports
        # are whole files, so this never conflicts and gives the same result if repeated.
        if _git(repo, "fetch", "origin", branch, check=False).returncode == 0:
            _git(repo, "reset", "--hard", "FETCH_HEAD")
            unpushed = False
        data = repo / "data"
        data.mkdir(exist_ok=True)
        for path in src.iterdir():
            # only finished table files: a leg killed mid-write can leave a *.csv.tmp behind
            if path.is_file() and path.suffix == ".csv":
                shutil.copy2(path, data / path.name)
        _git(repo, "add", "data")
        if _git(repo, "diff", "--cached", "--quiet", check=False).returncode == 0:
            # nothing new to commit: done, unless an earlier attempt's commit is still unpushed
            if not unpushed:
                return False
        else:
            _git(repo, "commit", "-m", message)
        unpushed = True
        pushed = _git(repo, "push", "origin", branch, check=False)
        if pushed.returncode == 0:
            return True
        print(pushed.stderr, file=sys.stderr)
        time.sleep(attempt + 1)
    raise RuntimeError(f"could not push {branch} after {PUSH_ATTEMPTS} attempts")


if __name__ == "__main__":
    pushed = publish(Path.cwd(), Path(sys.argv[1]), sys.argv[2])
    print("published" if pushed else "nothing to publish")
