"""W-0153: the `live` label decides what the public site shows."""

from typing import Any

import pytest

from src.live_ref import choose

REPO = "owner/site"


def pull(number: int, *labels: str, repo: str | None = REPO) -> dict[str, Any]:
    return {
        "number": number,
        "labels": [{"name": name} for name in labels],
        "head": {
            "sha": f"sha{number}",
            "ref": f"branch{number}",
            "repo": {"full_name": repo} if repo else None,
        },
    }


def test_the_labelled_pull_request_is_published_and_otherwise_main() -> None:
    assert choose([pull(1, "bug"), pull(2, "bug", "live")], REPO, "main1")[0] == "sha2"
    assert choose([pull(1, "bug")], REPO, "main1")[0] == "main1"
    assert choose([], REPO, "main1")[0] == "main1"


def test_a_new_commit_on_the_labelled_branch_reads_as_a_change() -> None:
    before, after = pull(2, "live"), pull(2, "live")
    after["head"]["sha"] = "other"
    assert choose([before], REPO, "main1")[1] != choose([after], REPO, "main1")[1]


def test_a_fork_is_never_published() -> None:
    forks = [pull(1, "live", repo="stranger/site"), pull(2, "live", repo=None)]
    assert choose(forks, REPO, "main1")[0] == "main1"


def test_two_labelled_pull_requests_publish_nothing() -> None:
    with pytest.raises(ValueError, match="#1, #2"):
        choose([pull(1, "live"), pull(2, "live")], REPO, "main1")
