"""Pull the datasets named in data/datasets.tsv at pinned commits into data/<owner>__<repo>/.

Writes data/MANIFEST.json (origin, commit, licence-file flag, per-file sha256) and data/README.md.
Commits are pinned in data/pins.json; delete a pin to move that repo to its current HEAD.
Usage: python3 -I pull_datasets.py DATA_DIR
"""

import fnmatch
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DATA = Path(sys.argv[1])
FORMATS = {
    ".json": "json",
    ".csv": "csv",
    ".tsv": "tsv",
    ".sql": "sql",
    ".yaml": "yaml",
    ".db": "sqlite",
    ".sqlite": "sqlite",
    ".txt": "text",
    ".md": "markdown",
}


def git(gd, *args, binary=False):
    out = subprocess.run(["git", "--git-dir", str(gd), *args], capture_output=True, check=True)
    return out.stdout if binary else out.stdout.decode("utf-8", "replace")


def spec():
    for line in (DATA / "datasets.tsv").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            repo, pattern, role = line.split("\t")
            yield repo, pattern, role


def main():
    pins_path = DATA / "pins.json"
    pins = json.loads(pins_path.read_text()) if pins_path.exists() else {}
    by_repo = {}
    for repo, pattern, role in spec():
        by_repo.setdefault(repo, []).append((pattern, role))
    manifest = {}
    with tempfile.TemporaryDirectory() as tmp:
        for repo, rules in by_repo.items():
            gd = Path(tmp) / repo.replace("/", "__")
            subprocess.run(
                [
                    "git",
                    "clone",
                    "-q",
                    "--bare",
                    "--filter=blob:none",
                    "--no-tags",
                    f"https://github.com/{repo}",
                    str(gd),
                ],
                check=True,
            )
            sha = pins.get(repo) or git(gd, "rev-parse", "HEAD").strip()
            pins[repo] = sha
            tree = [line.split("\t", 1)[1] for line in git(gd, "ls-tree", "-r", sha).splitlines()]
            out_dir = DATA / repo.replace("/", "__")
            if out_dir.exists():
                shutil.rmtree(out_dir)
            files, license_file = [], None
            for pattern, role in rules:
                for path in (p for p in tree if fnmatch.fnmatch(p.lower(), pattern.lower())):
                    blob = git(gd, "show", f"{sha}:{path}", binary=True)
                    dest = out_dir / path
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(blob)
                    files.append(
                        {
                            "path": path,
                            "bytes": len(blob),
                            "sha256": hashlib.sha256(blob).hexdigest(),
                            "format": FORMATS.get(Path(path).suffix.lower(), "other"),
                            "role": role,
                        }
                    )
            for path in tree:
                if "/" not in path and path.lower().startswith(("license", "licence", "copying")):
                    (out_dir).mkdir(parents=True, exist_ok=True)
                    (out_dir / path).write_bytes(git(gd, "show", f"{sha}:{path}", binary=True))
                    license_file = path
            manifest[repo] = {
                "url": f"https://github.com/{repo}",
                "commit": sha,
                "commit_date": git(gd, "log", "-1", "--format=%cI", sha).strip(),
                "license_file": license_file,
                "files": files,
            }
            print(
                f"{repo}: {len(files)} files, {sum(f['bytes'] for f in files) / 1e6:.1f} MB",
                flush=True,
            )
    pins_path.write_text(json.dumps(pins, indent=1, sort_keys=True) + "\n")
    (DATA / "MANIFEST.json").write_text(json.dumps(manifest, indent=1) + "\n")
    write_readme(manifest)


def write_readme(manifest):
    total = sum(f["bytes"] for m in manifest.values() for f in m["files"])
    lines = [
        "# Third-party datasets",
        "",
        "Copies of public Grateful Dead datasets, pulled by `../code/pull_datasets.py` from `datasets.tsv` at the commits",
        "in `pins.json`. Nothing here was modified. Each file's origin, commit and sha256 are in `MANIFEST.json`.",
        "",
        f"{len(manifest)} source repos, {sum(len(m['files']) for m in manifest.values())} files, {total / 1e6:.0f} MB.",
        "",
        "Licences belong to the upstream authors. Repos without a licence file are marked `none`: that means no",
        "stated terms, not permission. Check upstream before making this repository public or redistributing.",
        "",
        "| directory | format | files | MB | licence file | commit |",
        "|---|---|---|---|---|---|",
    ]
    for repo, m in sorted(manifest.items()):
        fmts = ", ".join(sorted({f["format"] for f in m["files"]}))
        mb = sum(f["bytes"] for f in m["files"]) / 1e6
        lines.append(
            f"| [`{repo.replace('/', '__')}`]({m['url']}) | {fmts} | {len(m['files'])} | {mb:.1f} | "
            f"{m['license_file'] or 'none'} | `{m['commit'][:10]}` |"
        )
    (DATA / "README.md").write_text("\n".join(lines) + "\n")


main()
