"""Publishing a leg's exports to a data branch (never main)."""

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


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    # ignore any signing or hook settings injected through the environment
    monkeypatch.setenv("GIT_CONFIG_COUNT", "0")
    remote = tmp_path / "remote.git"
    work = tmp_path / "work"
    git(tmp_path, "init", "--bare", "-b", "main", str(remote))
    git(tmp_path, "init", "-b", "work", str(work))
    git(work, "config", "user.email", "t@example.test")
    git(work, "config", "user.name", "t")
    (work / "README").write_text("x\n")
    git(work, "add", ".")
    git(work, "commit", "-m", "code")
    git(work, "remote", "add", "origin", str(remote))
    return work, remote


def _exports(path: Path, text: str) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    (path / "events.csv").write_text(text)
    return path


def test_a_leg_is_committed_and_pushed_to_the_data_branch_not_main(repo, tmp_path):
    work, remote = repo
    src = _exports(tmp_path / "out", "a\n")
    assert publish.publish(work, src, "data/populate", "leg 1") is True
    assert git(remote, "show", "data/populate:data/events.csv") == "a"
    assert "main" not in git(remote, "branch", "--list")


def test_the_next_leg_builds_on_the_branch_and_keeps_history(repo, tmp_path):
    work, remote = repo
    publish.publish(work, _exports(tmp_path / "o1", "a\n"), "data/populate", "leg 1")
    git(work, "checkout", "work")  # a new job starts from the code branch again
    publish.publish(work, _exports(tmp_path / "o2", "a\nb\n"), "data/populate", "leg 2")
    assert git(remote, "show", "data/populate:data/events.csv") == "a\nb"
    assert git(remote, "rev-list", "--count", "data/populate").isdigit()
    assert int(git(remote, "rev-list", "--count", "data/populate")) == 3  # code + two legs


def test_a_leg_that_changes_nothing_makes_no_commit(repo, tmp_path):
    work, remote = repo
    src = _exports(tmp_path / "o", "a\n")
    publish.publish(work, src, "data/populate", "leg 1")
    git(work, "checkout", "work")
    assert publish.publish(work, src, "data/populate", "leg 2") is False
    assert int(git(remote, "rev-list", "--count", "data/populate")) == 2


def test_missing_exports_publish_nothing(repo, tmp_path):
    work, remote = repo
    assert publish.publish(work, tmp_path / "nope", "data/populate", "x") is False


def test_refuses_to_publish_to_the_branch_it_runs_from(repo, tmp_path):
    work, _ = repo
    with pytest.raises(ValueError):
        publish.publish(work, _exports(tmp_path / "o", "a\n"), "work", "x")
