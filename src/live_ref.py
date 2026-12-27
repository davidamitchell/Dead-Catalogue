"""Which commit the live site publishes (W-0153, ADR-0033).

The open pull request labelled `live` when there is one, otherwise main. Workflows pipe
in GitHub's list of open pull requests: `python -m src.live_ref <owner/repo> <main sha>`. It
prints `ref=` and `what=` lines in the form GitHub's step outputs take.
"""

from __future__ import annotations

import json
import sys
from typing import Any

LABEL = "live"


def choose(pulls: list[dict[str, Any]], repo: str, main_sha: str) -> tuple[str, str]:
    """The commit to publish, and what it is in words.

    The words name a branch's commit, so the hourly check sees a push the label workflow missed.

    A pull request from a fork is never published: its code would run with the right to deploy.
    """
    live = [
        p
        for p in pulls
        if any(label["name"] == LABEL for label in p["labels"])
        and (p["head"]["repo"] or {}).get("full_name") == repo
    ]
    if len(live) > 1:
        numbers = ", ".join(f"#{p['number']}" for p in live)
        raise ValueError(
            f"Pull requests {numbers} are all labelled '{LABEL}'. Leave the label on one of them."
        )
    if live:
        head = live[0]["head"]
        what = f"pull request #{live[0]['number']} (branch {head['ref']}, commit {head['sha'][:7]})"
        return head["sha"], what
    return main_sha, "main"


def main(argv: list[str]) -> int:
    try:
        sha, what = choose(json.load(sys.stdin), argv[0], argv[1])
    except ValueError as error:
        print(f"::error::{error}", file=sys.stderr)
        return 1
    print(f"::notice::Publishing {what}", file=sys.stderr)
    print(f"ref={sha}")
    print(f"what={what}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
