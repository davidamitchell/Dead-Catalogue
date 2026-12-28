"""W-0153: open pull requests are previewed on the site, and leave no trace once closed."""

from pathlib import Path
from typing import Any

from src.previews import compose, plan, sites

REPO = "owner/site"
SHELL = (
    '<title>{name} · Dead Catalogue</title><header class="site"><nav>\n'
    '    <a href="index.html">Dead Catalogue</a>\n    <a href="years.html">Years</a></nav></header>'
)


def pull(number: int, repo: str = REPO) -> dict[str, Any]:
    return {
        "number": number,
        "title": "Sets <b> & songs",
        "html_url": f"https://github.com/{REPO}/pull/{number}",
        "draft": False,
        "created_at": "2026-12-01T00:00:00Z",
        "head": {"sha": f"new{number}", "ref": f"branch{number}", "repo": {"full_name": repo}},
    }


def run(sha: str, repo: str = REPO) -> dict[str, Any]:
    return {
        "head_sha": sha,
        "updated_at": "2026-12-02T00:00:00Z",
        "head_repository": {"full_name": repo},
    }


def github(pulls: list[dict[str, Any]], runs: dict[str, list[dict[str, Any]]]) -> Any:
    def api(path: str) -> Any:
        if "/runs?" in path:
            branch = path.split("branch=")[1].split("&")[0]
            return {"workflow_runs": runs.get(branch, [])}
        if "/files" in path:
            return [
                {"filename": "docs/years.html", "status": "modified"},
                {"filename": "docs/gone.html", "status": "removed"},
                {"filename": "src/a.py", "status": "added"},
            ]
        return pulls

    return api


def write_site(folder: Path) -> None:
    (folder / "songs").mkdir(parents=True)
    for name in ("index.html", "years.html", "songs/index.html"):
        (folder / name).write_text(SHELL.format(name=name))


def test_only_commits_that_passed_their_checks_are_built() -> None:
    runs = {"main": [run("fork", "stranger/site"), run("m1")], "branch1": [run("old1")]}
    what = plan(github([pull(1), pull(2), pull(3, "stranger/site")], runs), REPO)
    assert sites(what) == [{"name": "main", "sha": "m1"}, {"name": "pr-1", "sha": "old1"}]
    assert [p["number"] for p in what["previews"]] == [1, 2]


def test_open_pull_requests_get_a_folder_and_a_place_on_the_preview_page(tmp_path: Path) -> None:
    runs = {"main": [run("m1")], "branch1": [run("old1")], "branch2": [run("new2")]}
    what = plan(github([pull(1), pull(2), pull(4)], runs), REPO)
    write_site(tmp_path / "in/site-main")
    write_site(tmp_path / "in/site-pr-1")
    compose(what, tmp_path / "in", tmp_path / "out")

    page = (tmp_path / "out/preview/index.html").read_text()
    assert 'href="pr-1/index.html"' in page and 'href="pr-1/years.html"' in page
    assert "A newer commit, new1, has not passed" in page
    assert "commit new2 did not build" in page and "no commit has passed" in page
    assert "Sets &lt;b&gt; &amp; songs" in page and "<b>" not in page
    assert (
        'href="../preview/index.html">Preview<' in (tmp_path / "out/songs/index.html").read_text()
    )
    inside = (tmp_path / "out/preview/pr-1/songs/index.html").read_text()
    assert 'href="../../index.html">Preview of pull request 1<' in inside


def test_an_unreadable_page_in_a_preview_does_not_stop_main(tmp_path: Path) -> None:
    runs = {"main": [run("m1")], "branch1": [run("new1")]}
    write_site(tmp_path / "in/site-main")
    write_site(tmp_path / "in/site-pr-1")
    (tmp_path / "in/site-pr-1/bad.html").write_bytes(b"\xff\xfe")
    compose(plan(github([pull(1)], runs), REPO), tmp_path / "in", tmp_path / "out")
    assert (tmp_path / "out/index.html").is_file()
    assert not (tmp_path / "out/preview/pr-1").exists()
    assert "did not build" in (tmp_path / "out/preview/index.html").read_text()


def test_with_nothing_open_the_site_is_mains_build_unchanged(tmp_path: Path) -> None:
    write_site(tmp_path / "in/site-main")
    compose(plan(github([], {"main": [run("m1")]}), REPO), tmp_path / "in", tmp_path / "out")
    names = {
        p.relative_to(tmp_path / "in/site-main") for p in (tmp_path / "in/site-main").rglob("*")
    }
    assert {p.relative_to(tmp_path / "out") for p in (tmp_path / "out").rglob("*")} == names
    assert (tmp_path / "out/index.html").read_text() == SHELL.format(name="index.html")
