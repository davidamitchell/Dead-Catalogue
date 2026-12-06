"""Profile coverage gaps of every file copied into data/ (read-only; writes discovery/gaps.json).
Per repo: distinct show dates in 1965-01-01..1995-07-09 found by regex over the file text, years with zero
or fewer than 10 dates, segue markers, and per-file date counts. Run: python3 -I code/profile_gaps.py"""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = {"csv", "tsv", "json", "jsonl", "yaml", "yml", "sql", "text", "markdown", "sqlite"}
ISO = re.compile(r"(?<!\d)(19[6-9]\d)-(\d\d)-(\d\d)(?!\d)")
YMD_SLASH = re.compile(r"(?<!\d)(19[6-9]\d)/(\d\d)/(\d\d)(?!\d)")
DASH_DMY = re.compile(r"(?<!\d)(\d\d)-(\d\d)-(19[6-9]\d)(?!\d)")
SLASH = re.compile(r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{2}|19\d\d)(?!\d)")
SEGUE_COL = re.compile(r"segue|transition|segued", re.I)


def dates(text):
    out = set()
    for y, m, d in ISO.findall(text):
        out.add(f"{y}-{m}-{d}")
    for y, m, d in YMD_SLASH.findall(text):
        out.add(f"{y}-{m}-{d}")
    dm = DASH_DMY.findall(text)  # order is resolved per file; ambiguous files are skipped
    if any(int(a) > 12 for a, _, _ in dm):
        out |= {f"{y}-{b}-{a}" for a, b, y in dm if int(b) <= 12}
    elif any(int(b) > 12 for _, b, _ in dm):
        out |= {f"{y}-{a}-{b}" for a, b, y in dm if int(a) <= 12}
    for m, d, y in SLASH.findall(text):
        y = int(y)
        y = y + 1900 if y < 100 else y
        if 1 <= int(m) <= 12 and 1 <= int(d) <= 31:
            out.add(f"{y}-{int(m):02d}-{int(d):02d}")
    return {x for x in out if "1965-01-01" <= x <= "1995-07-09"}


def main():
    man = json.load(open(ROOT / "data/MANIFEST.json"))
    res = {}
    for repo, m in man.items():
        per_file, allds, seg_cols, arrows = {}, set(), set(), 0
        for f in m["files"]:
            if f["format"] not in TEXT or f["bytes"] > 120_000_000:
                continue
            p = ROOT / "data" / repo.replace("/", "__") / f["path"]
            t = p.read_text(errors="replace")
            ds = dates(t)
            if ds:
                per_file[f["path"]] = len(ds)
                allds |= ds
            head = t[:3000]
            seg_cols |= set(SEGUE_COL.findall(head))
            arrows += t.count("->") + t.count(" > ")
        yc = Counter(d[:4] for d in allds)
        res[repo] = dict(
            n_dates=len(allds),
            first=min(allds, default=""),
            last=max(allds, default=""),
            years_missing=[y for y in range(1965, 1996) if yc[str(y)] == 0] if allds else [],
            years_sparse=[y for y in range(1965, 1996) if 0 < yc[str(y)] < 10],
            segue_columns=sorted({s.lower() for s in seg_cols}),
            arrow_markers=arrows,
            files_with_dates=dict(sorted(per_file.items(), key=lambda kv: -kv[1])[:5]),
        )
    (ROOT / "discovery/gaps.json").write_text(json.dumps(res, indent=1))
    print(len(res), "repos profiled")


if __name__ == "__main__":
    main()
