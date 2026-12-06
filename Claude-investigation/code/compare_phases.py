"""Headline comparison of two runs from their report_tables.md files.
Run: python3 -I compare_phases.py PHASE1_TABLES PHASE2_TABLES  > comparison.md"""

import re
import sys


def headline(path):
    t = open(path).read()
    out = {}
    for m in re.finditer(
        r"^\| (19\d0s|\d{4}s) \| [\d-]+ \(\d+\) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|",
        t,
        re.M,
    ):
        out.setdefault(m[1], {}).update(
            shows=int(m[2]), complete=int(m[3]), partial=int(m[4]), unknown=int(m[5])
        )
    for m in re.finditer(
        r"^### (\d{4}s) \(n = (\d+) COMPLETE shows\)\n\|[^\n]*\n\|[^\n]*\n\| 1 \| ([^|]+) \| (\d+) \|[^\n]*\| ([\d.]+) \|\n\| 2 \| ([^|]+) \|",
        t,
        re.M,
    ):
        out[m[1]].update(top=m[3].strip(), p1=m[5], second=m[6].strip())
    for m in re.finditer(
        r"^### (\d{4}s): eligible songs (\d+); pairs \d+; segue-excluded \d+; affinity-tested (\d+); survivors (\d+)",
        t,
        re.M,
    ):
        out[m[1]].update(elig=int(m[2]), aff_tested=int(m[3]), aff=int(m[4]))
    for m in re.finditer(r"^### (\d{4}s): anti-tested (\d+);[^;]*; survivors (\d+)", t, re.M):
        out[m[1]].update(anti_tested=int(m[2]), anti=int(m[3]))
    return out


def main():
    a, b = headline(sys.argv[1]), headline(sys.argv[2])
    print("| decade | metric | Phase 1 (4 lineages) | Phase 2 (7 lineages) |\n|---|---|---|---|")
    for d in a:
        for k, label in [
            ("shows", "aligned shows"),
            ("complete", "COMPLETE shows"),
            ("partial", "PARTIAL"),
            ("unknown", "SETLIST_UNKNOWN"),
            ("top", "most played"),
            ("p1", "P(rank 1)"),
            ("second", "runner-up"),
            ("elig", "eligible songs"),
            ("aff", "affinity survivors"),
            ("anti", "anti-affinity survivors"),
        ]:
            print(f"| {d} | {label} | {a[d].get(k, '')} | {b.get(d, {}).get(k, '')} |")


if __name__ == "__main__":
    main()
