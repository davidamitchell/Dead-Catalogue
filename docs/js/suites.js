// Suites and returns: fixed runs of songs, and songs played again later in the same show.
// Reads data/suites.json, built by `python -m src.main site`.
"use strict";

const LIST = 100;
const state = { data: null, tab: "suites", sort: "shows", find: "" };

function html(tag, text, parent, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (cls) node.className = cls;
  if (parent) parent.appendChild(node);
  return node;
}

const years = (a, b) => spaced([...new Set([a.slice(0, 4), b.slice(0, 4)])].map(yearLink), " to ");

function matches(names) {
  return !state.find || names.some((n) => n.toLowerCase().includes(state.find));
}

function drawSuites() {
  const body = document.getElementById("suite-rows");
  body.replaceChildren();
  const all = state.data.suites.filter((s) => matches(s.songs));
  const by = state.sort === "shows"
    ? (a, b) => b.shows - a.shows || b.songs.length - a.songs.length
    : (a, b) => b.songs.length - a.songs.length || b.shows - a.shows;
  const rows = [...all].sort(by).slice(0, LIST);
  const max = Math.max(1, ...state.data.suites.map((s) => s.shows));
  document.getElementById("suites-head").textContent = all.length
    ? `${all.length} suites${state.find ? ` with "${state.find}"` : ""}; ${rows.length} shown`
    : `No suite has a song matching "${state.find}"`;
  for (const s of rows) {
    const tr = html("tr", null, body);
    const cell = html("td", null, tr, "names");
    s.songs.forEach((name, i) => {
      cell.append(songLink(name));
      if (i < s.songs.length - 1) {
        // The link mark says how often this step was a segue in the suite's shows.
        const share = s.segue_links[i] / s.shows;
        html("span", share >= 0.5 ? " > " : " , ", cell, "muted").title = `segue in ${Math.round(share * 100)}% of these shows`;
      }
    });
    html("td", String(s.shows), tr, "num");
    const barCell = html("td", null, tr, "barcell");
    html("span", null, barCell, "bar").style.width = `${Math.max(2, Math.round((s.shows / max) * 100))}%`;
    html("td", null, tr, "names").append(...years(s.first, s.last));
  }
}

function drawReturns() {
  const body = document.getElementById("return-rows");
  body.replaceChildren();
  const rows = state.data.returns.filter((r) => matches([r.song, ...r.between.flatMap(([run]) => run)]));
  document.getElementById("returns-head").textContent = rows.length
    ? `${rows.length} songs the band returned to within a show`
    : `No return matches "${state.find}"`;
  for (const r of rows.slice(0, LIST)) {
    const tr = html("tr", null, body);
    html("td", null, tr).append(songLink(r.song));
    html("td", String(r.shows), tr, "num");
    html("td", null, tr, "names").append(...years(r.first, r.last));
    const between = html("td", null, tr, "names");
    r.between.forEach(([run, n], i) => between.append(...spaced(run.map(songLink), " > "), ` (${n})${i < r.between.length - 1 ? "; " : ""}`));
  }
}

function render() {
  document.getElementById("suites").hidden = state.tab !== "suites";
  document.getElementById("returns").hidden = state.tab !== "returns";
  document.getElementById("sorts").hidden = state.tab !== "suites";
  for (const b of document.querySelectorAll("[data-tab]")) b.setAttribute("aria-pressed", String(b.dataset.tab === state.tab));
  for (const b of document.querySelectorAll("[data-sort]")) b.setAttribute("aria-pressed", String(b.dataset.sort === state.sort));
  if (state.tab === "suites") drawSuites(); else drawReturns();
  const n = state.data.notes;
  document.getElementById("notes").textContent =
    `From ${n.shows_with_setlist} shows with a setlist. A suite is at least ${n.min_length} songs in the same order within a set, in at least ${n.min_shows} shows; ` +
    `${n.segments.join(", ")} are skipped, and a run inside a longer run seen in as many shows is listed only as the longer run. ` +
    `">" marks a step that was a segue in at least half of the suite's shows, "," one that mostly was not. ` +
    `A return is a song played again later in the same show, not straight after itself; when only segments such as Drums and Space came between, those are listed. Counts are observed; how often common songs would line up by chance is not yet tested.`;
}

async function main() {
  try {
    const res = await fetch("data/suites.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  for (const b of document.querySelectorAll("[data-tab]")) b.onclick = () => { state.tab = b.dataset.tab; render(); };
  for (const b of document.querySelectorAll("[data-sort]")) b.onclick = () => { state.sort = b.dataset.sort; render(); };
  const find = document.getElementById("find");
  find.oninput = () => { state.find = find.value.trim().toLowerCase(); render(); };
  render();
}

main();
