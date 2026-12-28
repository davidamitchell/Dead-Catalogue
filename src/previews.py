"""Previews of open pull requests on the published site (W-0153, ADR-0033).

The Pages workflow runs this twice, from main's own code:

- `python -m src.previews plan <plan.json>` asks GitHub for the open pull requests and the newest
  commit that passed CI on each and on main. It writes the plan and prints the builds to run as a
  step output.
- `python -m src.previews compose <plan.json> <built sites> <out>` puts main's build at the root,
  each pull request's build in `preview/pr-<number>/`, and writes `preview/index.html` with a link
  to it in main's menu. With no open pull request there is no page, folder or link.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from html import escape, unescape
from pathlib import Path
from typing import Any
from urllib.parse import quote

from src.songpages import page

Api = Callable[[str], Any]

PER_PAGE = 100
FOLDER = "preview"
FIRST_MENU_LINK = re.compile(r'(<header class="site"><nav>\s*<a [^>]*>[^<]*</a>)')
TITLE = re.compile(r"<title>(.*?)</title>", re.DOTALL)
LOCAL_TIME = """  <script>
    for (const t of document.querySelectorAll("time")) {
      t.textContent = new Date(t.dateTime).toLocaleString([], { dateStyle: "medium", timeStyle: "short" });
    }
  </script>"""


def _github(path: str) -> Any:
    done = subprocess.run(["gh", "api", path], check=True, stdout=subprocess.PIPE, text=True)
    return json.loads(done.stdout)


def _every(api: Api, path: str) -> list[dict[str, Any]]:
    """All pages of a GitHub list."""
    items: list[dict[str, Any]] = []
    number = 1
    while True:
        batch = api(f"{path}{'&' if '?' in path else '?'}per_page={PER_PAGE}&page={number}")
        items += batch
        if len(batch) < PER_PAGE:
            return items
        number += 1


def _passed(api: Api, repo: str, branch: str, since: str = "") -> dict[str, str] | None:
    """The newest commit of a branch that passed CI, and when. `since` leaves out runs of an
    earlier pull request from a branch of the same name; a fork's branch is another repository's."""
    path = (
        f"repos/{repo}/actions/workflows/ci.yml/runs?status=success&branch={quote(branch, safe='')}"
    )
    if since:
        path += f"&created={quote('>=' + since, safe='')}"
    for run in api(f"{path}&per_page={PER_PAGE}")["workflow_runs"]:
        if (run["head_repository"] or {}).get("full_name") == repo:
            return {"sha": run["head_sha"], "passed": run["updated_at"]}
    return None


def plan(api: Api, repo: str) -> dict[str, Any]:
    """What to publish. Pull requests from forks are left out: their code is a stranger's."""
    main = _passed(api, repo, "main")
    if main is None:
        raise LookupError("No commit on main has passed CI, so there is nothing to publish.")
    previews = []
    for pull in _every(api, f"repos/{repo}/pulls?state=open"):
        if (pull["head"]["repo"] or {}).get("full_name") != repo:
            continue
        files = _every(api, f"repos/{repo}/pulls/{pull['number']}/files")
        previews.append(
            {
                "number": pull["number"],
                "title": pull["title"],
                "url": pull["html_url"],
                "draft": pull["draft"],
                "head": pull["head"]["sha"],
                "commit": _passed(api, repo, pull["head"]["ref"], pull["created_at"]),
                "changed": sorted(
                    name.removeprefix("docs/")
                    for name in (f["filename"] for f in files if f["status"] != "removed")
                    if name.startswith("docs/") and name.endswith(".html")
                ),
            }
        )
    return {"main": main, "previews": previews}


def sites(what: dict[str, Any]) -> list[dict[str, str]]:
    """The builds a plan needs: main, and each pull request with a commit that passed CI."""
    return [{"name": "main", "sha": what["main"]["sha"]}] + [
        {"name": f"pr-{p['number']}", "sha": p["commit"]["sha"]}
        for p in what["previews"]
        if p["commit"]
    ]


def _add_menu_link(site: Path, target: Path, text: str) -> None:
    """Put a link second in the menu of every page, where a phone shows it without scrolling."""
    for path in site.rglob("*.html"):
        href = escape(Path(os.path.relpath(target, path.parent)).as_posix())
        link = f'\\1\n    <a href="{href}">{escape(text)}</a>'
        path.write_text(FIRST_MENU_LINK.sub(link, path.read_text("utf-8"), count=1), "utf-8")


def _page_name(path: Path) -> str:
    found = TITLE.search(path.read_text("utf-8"))
    return unescape(found[1]).removesuffix(" · Dead Catalogue") if found else path.name


def _entry(preview: dict[str, Any], folder: Path) -> str:
    """One pull request on the Preview page."""
    commit, built = preview["commit"], folder.is_dir()
    draft = " (draft)" if preview["draft"] else ""
    lines = [f"    <h2>{escape(preview['title'])}</h2>"]
    links = []
    if built:
        links.append((f"{folder.name}/index.html", "Open the preview"))
        lines.append(
            f"    <p>Shows commit {commit['sha'][:7]}, checked "
            f'<time datetime="{escape(commit["passed"])}">{escape(commit["passed"])}</time>.</p>'
        )
    elif commit:
        lines.append(f"    <p>No preview: commit {commit['sha'][:7]} did not build.</p>")
    else:
        lines.append("    <p>No preview yet: no commit has passed its checks.</p>")
    if commit and commit["sha"] != preview["head"]:
        lines.append(
            f"    <p>A newer commit, {preview['head'][:7]}, has not passed its checks.</p>"
        )
    links.append((preview["url"], f"Pull request {preview['number']}{draft} on GitHub"))
    lines.append(_links(links))
    changed = [name for name in preview["changed"] if (folder / name).is_file()]
    if changed:
        pages = [(f"{folder.name}/{quote(name)}", _page_name(folder / name)) for name in changed]
        lines.append(
            f'    <details class="perf-box"><summary>Pages changed ({len(pages)})</summary>'
            f"\n{_links(pages)}\n    </details>"
        )
    return "\n".join(lines)


def _links(links: list[tuple[str, str]]) -> str:
    rows = "".join(
        f'\n      <li><a href="{escape(href)}"><span>{escape(text)}</span></a></li>'
        for href, text in links
    )
    return f'    <ul class="links">{rows}\n    </ul>'


def compose(what: dict[str, Any], built: Path, out: Path) -> None:
    """Assemble the site to publish from the separate builds, one folder each, named as the
    workflow names their artifacts: `site-main`, `site-pr-<number>`. A pull request with a page
    that is not readable text is shown as not built, so it cannot hold up main."""
    shutil.copytree(built / "site-main", out)
    if not what["previews"]:
        return
    root = out / FOLDER
    index = root / "index.html"
    _add_menu_link(out, index, "Preview")
    root.mkdir()
    body = [
        "    <h1>Preview</h1>",
        '    <p class="lede">Work in progress, not yet part of the site.</p>',
    ]
    for preview in what["previews"]:
        folder = root / f"pr-{preview['number']}"
        source = built / f"site-{folder.name}"
        if source.is_dir():
            shutil.copytree(source, folder)
            try:
                _add_menu_link(folder, index, f"Preview of pull request {preview['number']}")
            except UnicodeDecodeError:
                shutil.rmtree(folder)
        body.append(_entry(preview, folder))
    index.write_text(page("Preview", "\n".join(body), script=LOCAL_TIME), "utf-8")


def main(argv: list[str]) -> int:
    command, plan_file, *rest = argv
    if command == "plan":
        what = plan(_github, os.environ["GITHUB_REPOSITORY"])
        Path(plan_file).write_text(json.dumps(what), "utf-8")
        print(f"sites={json.dumps(sites(what))}")
    else:
        compose(json.loads(Path(plan_file).read_text("utf-8")), Path(rest[0]), Path(rest[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
