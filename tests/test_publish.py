"""Publishing a leg's exports onto the branch the run started from."""

from __future__ import annotations

import importlib.util
import subprocess
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "publish", Path(__file__).parent.parent / "scripts" / "publish.py"
)
publish = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publish)


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout.strip()


def _clone(tmp_path: Path, remote: Path, name: str) -> Path:
    work = tmp_path / name
    git(tmp_path, "clone", "-q", str(remote), str(work))
    git(work, "config", "user.email", "t@example.test")
    git(work, "config", "user.name", "t")
    return work


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    # ignore any signing or hook settings injected through the environment
    monkeypatch.setenv("GIT_CONFIG_COUNT", "0")
    remote = tmp_path / "remote.git"
    git(tmp_path, "init", "--bare", "-b", "main", str(remote))
    seed = tmp_path / "seed"
    git(tmp_path, "init", "-b", "main", str(seed))
    git(seed, "config", "user.email", "t@example.test")
    git(seed, "config", "user.name", "t")
    (seed / "README").write_text("x\n")
    git(seed, "add", ".")
    git(seed, "commit", "-m", "code")
    git(seed, "remote", "add", "origin", str(remote))
    git(seed, "push", "-q", "origin", "main")
    return _clone(tmp_path, remote, "work"), remote


def _exports(path: Path, text: str) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    (path / "events.csv").write_text(text)
    return path


def test_a_leg_is_committed_and_pushed_to_the_branch_it_ran_from(repo, tmp_path):
    work, remote = repo
    git(work, "checkout", "-q", "-b", "feature")
    assert publish.publish(work, _exports(tmp_path / "o", "a\n"), "leg 1") is True
    assert git(remote, "show", "feature:data/events.csv") == "a"
    assert "data" not in git(remote, "show", "main:README")


def test_running_from_main_publishes_to_main(repo, tmp_path):
    work, remote = repo
    publish.publish(work, _exports(tmp_path / "o", "a\n"), "leg 1")
    assert git(remote, "show", "main:data/events.csv") == "a"


def test_a_leg_that_changes_nothing_makes_no_commit(repo, tmp_path):
    work, remote = repo
    src = _exports(tmp_path / "o", "a\n")
    publish.publish(work, src, "leg 1")
    assert publish.publish(work, src, "leg 2") is False
    assert int(git(remote, "rev-list", "--count", "main")) == 2


def test_a_branch_that_moved_during_the_leg_is_rebased_onto(repo, tmp_path):
    work, remote = repo
    other = _clone(tmp_path, remote, "other")
    (other / "NOTES").write_text("n\n")
    git(other, "add", ".")
    git(other, "commit", "-m", "more code")
    git(other, "push", "-q", "origin", "main")
    assert publish.publish(work, _exports(tmp_path / "o", "a\n"), "leg 1") is True
    assert git(remote, "show", "main:NOTES") == "n"
    assert git(remote, "show", "main:data/events.csv") == "a"


def test_missing_exports_publish_nothing(repo, tmp_path):
    work, _ = repo
    assert publish.publish(work, tmp_path / "nope", "x") is False
