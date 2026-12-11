"""Commit a run leg's exports to a data branch and push it. Never touches main.

Usage: publish.py SRC_DIR BRANCH MESSAGE

Each leg builds on the branch's last commit, so the branch holds one commit per
leg that changed anything, and a stopped run loses at most the leg in progress.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=repo, check=check, capture_output=True, text=True)


def publish(repo: Path, src: Path, branch: str, message: str) -> bool:
    """Returns True when a commit was pushed."""
    if branch in ("main", "master"):
        raise ValueError("never publish to the main branch")
    if _git(repo, "branch", "--show-current").stdout.strip() == branch:
        raise ValueError("never publish to the branch the run started from")
    if not src.is_dir() or not any(src.iterdir()):
        return False
    fetched = _git(repo, "fetch", "origin", branch, check=False).returncode == 0
    _git(repo, "checkout", "-B", branch, "FETCH_HEAD" if fetched else "HEAD")
    data = repo / "data"
    data.mkdir(exist_ok=True)
    for path in src.iterdir():
        if path.is_file():
            shutil.copy2(path, data / path.name)
    _git(repo, "add", "data")
    if _git(repo, "diff", "--cached", "--quiet", check=False).returncode == 0:
        return False
    _git(repo, "commit", "-m", message)
    _git(repo, "push", "origin", branch)
    return True


if __name__ == "__main__":
    pushed = publish(Path.cwd(), Path(sys.argv[1]), sys.argv[2], sys.argv[3])
    print("published" if pushed else "nothing to publish")
