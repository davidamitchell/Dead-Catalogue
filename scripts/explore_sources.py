"""Run the source exploration through the polite fetch client and write build/explore/."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import httpx

from src.explore import SEEDS, explore
from src.fetch import Fetcher

UA = "Dead-Catalogue/0.1 (+https://github.com/davidamitchell/Dead-Catalogue)"


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    out = Path("build/explore")
    with httpx.Client(headers={"user-agent": UA}, timeout=30) as client:
        outcome = explore(Fetcher(client, out / "_cache"), SEEDS, out)
    for url, result in outcome.items():
        print(f"{result}\t{url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
