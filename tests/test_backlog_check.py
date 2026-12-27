"""W-0096: the backlog-first rule a pull request check applies to each commit."""

from src.backlog_check import problem, statuses

BACKLOG = """# Backlog

## W-0001

status: needing_refinement

## W-0002

status: active
"""


def test_a_commit_must_name_an_item_and_work_needs_a_started_one() -> None:
    items = statuses(BACKLOG)
    assert problem("Fix the page", ["docs/a.html"], items) is not None
    assert problem("Fix the page (W-0009)", ["docs/a.html"], items) is not None
    assert problem("Fix the page (W-0001)", ["docs/a.html"], items) is not None
    assert problem("Fix the page (W-0002)", ["docs/a.html"], items) is None
    assert problem("Backlog: refine W-0001", ["BACKLOG.md"], items) is None
