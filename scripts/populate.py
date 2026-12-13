"""Fetch one month of shows live, build the database and data files under build/populate/.

Usage: populate.py [YEAR [MONTH ... | all]]  (default 1977 5)

Every configured act's public shows in the month come from jerrybase, with the
archive.org recordings for their dates matched to events. The committed `data/`
files are restored first (ADR-0011), so earlier months are kept. The new month is
loaded, written out, then loaded a second time to prove the files do not change.
The work is in `src/populate_run.py`; this script parses arguments and wires parts.
"""

from __future__ import annotations

import logging
import os
import signal
import sys
from pathlib import Path

from src.populate_run import populate
from src.runlog import configure, event
from src.runplan import RunSettings, parse_selection

COMMITTED = Path("data")
OUT = Path("build/populate")
log = logging.getLogger("populate")


def main(argv: list[str]) -> int:
    return populate(parse_selection(argv), RunSettings.from_environ(os.environ), OUT, COMMITTED)


def _stop(signum: int, _frame: object) -> None:
    raise KeyboardInterrupt(f"signal {signum}")


def run(argv: list[str]) -> int:
    configure(OUT / "run.jsonl")
    # a cancelled job gets SIGTERM; raising lets the open batch roll back and the log finish
    signal.signal(signal.SIGTERM, _stop)
    try:
        return main(argv)
    except KeyboardInterrupt as exc:
        event(log, "interrupted", level=logging.ERROR, reason=str(exc) or "interrupt")
        return 130
    except Exception as exc:
        # the last line of the log says why the run stopped, and the traceback precedes it
        log.exception("traceback")
        event(log, "failed", level=logging.ERROR, reason=f"{type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
