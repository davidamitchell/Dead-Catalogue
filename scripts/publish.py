"""Commit a run leg's exports onto the branch the run started from, and push.

Usage: publish.py SRC_DIR MESSAGE

A data refresh needs no pull request: the commit goes on the branch that was
checked out (main, a work branch, whatever the run was started from). If the
branch moved while the leg ran, the commit is rebased onto it before pushing.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

PUSH_ATTEMPTS = 4


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=repo, check=check, capture_output=True, text=True)


def publish(repo: Path, src: Path, message: str) -> bool:
    """Returns True when a commit was pushed."""
    branch = _git(repo, "branch", "--show-current").stdout.strip()
    if not branch:
        raise ValueError("no branch is checked out")
    if not src.is_dir() or not any(src.iterdir()):
        return False
    data = repo / "data"
    data.mkdir(exist_ok=True)
    for path in src.iterdir():
        if path.is_file():
            shutil.copy2(path, data / path.name)
    _git(repo, "add", "data")
    if _git(repo, "diff", "--cached", "--quiet", check=False).returncode == 0:
        return False
    _git(repo, "commit", "-m", message)
    for attempt in range(PUSH_ATTEMPTS):
        if _git(repo, "fetch", "origin", branch, check=False).returncode == 0:
            _git(repo, "rebase", "FETCH_HEAD")
        pushed = _git(repo, "push", "origin", branch, check=False)
        if pushed.returncode == 0:
            return True
        print(pushed.stderr, file=sys.stderr)
        time.sleep(attempt + 1)
    raise RuntimeError(f"could not push {branch} after {PUSH_ATTEMPTS} attempts")


if __name__ == "__main__":
    pushed = publish(Path.cwd(), Path(sys.argv[1]), sys.argv[2])
    print("published" if pushed else "nothing to publish")
