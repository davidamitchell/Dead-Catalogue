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


def _reject_pushes(remote: Path, times: int) -> None:
    hook = remote / "hooks" / "pre-receive"
    counter = remote / "rejected"
    counter.write_text("0")
    hook.write_text(
        f'#!/bin/sh\nn=$(cat "{counter}")\n'
        f'if [ "$n" -lt {times} ]; then echo $((n+1)) > "{counter}"; echo busy >&2; exit 1; fi\n'
    )
    hook.chmod(0o755)


def test_a_push_that_fails_once_is_retried(repo, tmp_path, monkeypatch):
    work, remote = repo
    monkeypatch.setattr(publish.time, "sleep", lambda s: None)
    git(work, "checkout", "-q", "-b", "feature")
    _reject_pushes(remote, 1)
    assert publish.publish(work, _exports(tmp_path / "o", "a\n"), "leg 1") is True
    assert git(remote, "show", "feature:data/events.csv") == "a"


def test_a_push_that_keeps_failing_raises_after_the_attempt_limit(repo, tmp_path, monkeypatch):
    work, remote = repo
    monkeypatch.setattr(publish.time, "sleep", lambda s: None)
    git(work, "checkout", "-q", "-b", "feature")
    _reject_pushes(remote, 99)
    with pytest.raises(RuntimeError, match="after 4 attempts"):
        publish.publish(work, _exports(tmp_path / "o", "a\n"), "leg 1")


def test_a_leg_wins_over_a_conflicting_change_on_the_branch(repo, tmp_path, monkeypatch):
    work, remote = repo
    git(work, "checkout", "-q", "-b", "feature")
    git(work, "push", "-q", "origin", "feature")
    other = _clone(tmp_path, remote, "other")
    git(other, "checkout", "-q", "feature")
    (other / "data").mkdir()
    (other / "data" / "events.csv").write_text("theirs\n")
    git(other, "add", ".")
    git(other, "commit", "-m", "someone else")
    git(other, "push", "-q", "origin", "feature")
    assert publish.publish(work, _exports(tmp_path / "o", "mine\n"), "leg 1") is True
    assert git(remote, "show", "feature:data/events.csv") == "mine"
    assert git(remote, "log", "--format=%s", "feature").splitlines()[:2] == [
        "leg 1",
        "someone else",
    ]
    assert git(work, "status", "--porcelain") == ""


def test_a_half_written_export_left_by_a_killed_leg_is_not_published(repo, tmp_path):
    work, remote = repo
    src = _exports(tmp_path / "o", "a\n")
    (src / "facts.csv.tmp").write_text("partial")
    publish.publish(work, src, "leg 1")
    assert git(remote, "ls-tree", "--name-only", "main", "data/") == "data/events.csv"


def test_a_file_github_would_warn_about_is_refused_before_any_push(repo, tmp_path, monkeypatch):
    """GitHub warns on files over 50 MiB and rejects them over 100 MiB; a leg must not
    find that out from a rejected push (W-0058)."""
    work, remote = repo
    monkeypatch.setattr(publish, "MAX_FILE_BYTES", 4)
    with pytest.raises(ValueError, match="events.csv"):
        publish.publish(work, _exports(tmp_path / "o", "too big\n"), "leg 1")
    assert "data" not in git(remote, "ls-tree", "--name-only", "main")


def test_every_committed_data_file_is_under_the_publish_limit():
    data = Path(__file__).parent.parent / "data"
    assert [p.name for p in data.glob("*.csv") if p.stat().st_size > publish.MAX_FILE_BYTES] == []
