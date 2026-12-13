"""What a populate run was asked to do: the selection from arguments, the settings from the environment."""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass

DEFAULT_YEAR = "1977"
DEFAULT_MONTH = "5"
NO_BUDGET_MINUTES = 1e9


@dataclass(frozen=True)
class Selection:
    years: list[int]
    months: list[int]

    def batch_keys(self) -> list[str]:
        return [f"{y}-{m:02d}" for y in self.years for m in self.months]

    def default_run_id(self) -> str:
        return f"populate-{self.years[0]}-{self.years[-1]}-{'-'.join(map(str, self.months))}"

    def describe(self) -> str:
        return f"{self.years[0]}-{self.years[-1]} months {' '.join(map(str, self.months))}"


def parse_selection(argv: list[str]) -> Selection:
    """`[YEAR[-YEAR] [MONTH ... | all]]`; with no months, May."""
    first, _, last = (argv[0] if argv else DEFAULT_YEAR).partition("-")
    years = list(range(int(first), int(last or first) + 1))
    rest = [m for m in argv[1:] if m] or [DEFAULT_MONTH]
    months = list(range(1, 13)) if rest == ["all"] else [int(m) for m in rest]
    return Selection(years, months)


@dataclass(frozen=True)
class RunSettings:
    resume: bool = False
    run_id: str | None = None
    budget_minutes: float = NO_BUDGET_MINUTES

    @classmethod
    def from_environ(cls, environ: Mapping[str, str]) -> RunSettings:
        return cls(
            resume=bool(environ.get("RESUME")),
            run_id=environ.get("RUN_ID") or None,
            budget_minutes=float(environ.get("BUDGET_MINUTES", NO_BUDGET_MINUTES)),
        )

    def seconds_left(self) -> float:
        return self.budget_minutes * 60

    def deadline(self, clock: Callable[[], float] = time.monotonic) -> float:
        return clock() + self.seconds_left()
