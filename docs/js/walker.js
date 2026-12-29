// Song walker: what precedes and follows a song within a set, against a stratified null.
// Reads data/transitions.json, built by `python -m src.main site`.
"use strict";

const START = 0, END = 1;
const LIST = 15;
const state = { data: null, song: null, to: null, order: "count", trail: [], into: null, from: null };

function html(tag, text, parent, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (cls) node.className = cls;
  if (parent) parent.appendChild(node);
  return node;
}

// The window of years (W-0134): counts, the stratified null (decade by kind of set), show
// counts and "never goes to" rebuilt from the per-year steps, the same way the build does.
function windowed() {
  const d = state.data;
  const lo = d.years.indexOf(state.yFrom), hi = d.years.indexOf(state.yTo);
  const edges = new Map(), strata = new Map();
  for (const [y, k, a, b, count, segues, via] of d.year_steps) {
    if (y < lo || y > hi) continue;
    const key = a * 1e5 + b;
    const e = edges.get(key) || [a, b, 0, 0, 0, 0];
    e[2] += count; e[3] += segues; e[4] += via;
    edges.set(key, e);
    const sk = `${Math.floor(d.years[y] / 10)}|${k}`;
    if (!strata.has(sk)) strata.set(sk, { total: 0, out: new Map(), into: new Map() });
    const st = strata.get(sk);
    st.total += count;
    st.out.set(a, (st.out.get(a) || 0) + count);
    st.into.set(b, (st.into.get(b) || 0) + count);
  }
  const expected = new Map();
  for (const st of strata.values()) {
    for (const [a, na] of st.out) for (const [b, nb] of st.into) {
      const key = a * 1e5 + b;
      expected.set(key, (expected.get(key) || 0) + (na * nb) / st.total);
    }
  }
  for (const [key, e] of edges) e[5] = expected.get(key) || 0;
  const avoided = {};
  for (const [key, e] of expected) {
    const a = Math.floor(key / 1e5), b = key % 1e5;
    if (edges.has(key) || a === b || a <= END || b <= END || e < d.notes.min_expected_avoided) continue;
    (avoided[a] = avoided[a] || []).push([b, e]);
  }
  for (const list of Object.values(avoided)) list.sort((x, y) => y[1] - x[1] || x[0] - y[0]);
  const showsWith = new Array(d.songs.length).fill(0);
  for (const [y, song, n] of d.year_shows_with) if (y >= lo && y <= hi) showsWith[song] += n;
  let shows = 0;
  for (let y = lo; y <= hi; y++) shows += d.year_shows[y];
  return { edges: [...edges.values()], avoided, showsWith, shows };
}

function index() {
  state.view = windowed();
  state.into = new Map();
  state.from = new Map();
  for (const [a, b, count, segues, via, expected] of state.view.edges) {
    const e = { a, b, count, segues, via, expected };
    if (!state.from.has(a)) state.from.set(a, []);
    state.from.get(a).push(e);
    if (!state.into.has(b)) state.into.set(b, []);
    state.into.get(b).push(e);
  }
}

function ratio(e) {
  return e.expected > 0 ? e.count / e.expected : Infinity;
}

function ordered(edges) {
  const by = state.order === "count"
    ? (x, y) => y.count - x.count || ratio(y) - ratio(x)
    : (x, y) => ratio(y) - ratio(x) || y.count - x.count;
  // Above-chance order needs a count that can tell signal from noise: at least 3.
  const pool = state.order === "count" ? edges : edges.filter((e) => e.count >= 3);
  return [...pool].sort(by).slice(0, LIST);
}

function row(body, e, other, max, segueKnown) {
  const tr = html("tr", null, body);
  const name = html("td", null, tr);
  if (other === START || other === END) {
    html("span", state.data.songs[other], name, "muted");
  } else {
    name.append(walkLink(other));
  }
  if (e.via) html("span", `via segment ${Math.round((100 * e.via) / e.count)}%`, name, "tag");
  html("td", String(e.count), tr, "num");
  const cell = html("td", null, tr, "barcell");
  html("span", null, cell, "bar").style.width = `${Math.max(2, Math.round((e.count / max) * 100))}%`;
  html("td", e.expected > 0 ? `${ratio(e).toFixed(1)}× chance` : "", tr, "num muted");
  html("td", segueKnown && e.a !== START ? `segue ${Math.round((100 * e.segues) / e.count)}%` : "", tr, "muted");
}

function draw() {
  const s = state.song;
  const before = state.into.get(s) || [];
  const after = state.from.get(s) || [];
  const max = Math.max(1, ...before.map((e) => e.count), ...after.map((e) => e.count));
  const name = state.data.songs[s];
  document.getElementById("before-h").replaceChildren("Comes before ", songLink(name));
  document.getElementById("after-h").replaceChildren(songLink(name), " goes to");
  for (const [id, edges, side] of [["before", before, "a"], ["after", after, "b"]]) {
    const body = document.getElementById(id);
    body.replaceChildren();
    const shown = ordered(edges);
    const unplayed = !state.view.showsWith[s];
    const empty = unplayed ? `Not played ${state.yFrom} to ${state.yTo}.` : edges.length ? "None with a count of at least 3." : "None.";
    if (!shown.length) html("td", empty, html("tr", null, body), "muted");
    for (const e of shown) row(body, e, e[side], max, true);
  }
  const never = document.getElementById("never");
  never.replaceChildren();
  const avoided = (state.view.avoided[s] || []).slice(0, LIST);
  document.getElementById("never-h").replaceChildren(songLink(name), " never goes to");
  document.getElementById("never-note").replaceChildren(...linkedText(!state.view.showsWith[s]
    ? `Not played ${state.yFrom} to ${state.yTo}.`
    : avoided.length
    ? `Songs never played straight after ${name}, although chance would expect at least ${state.data.notes.min_expected_avoided}. Chance here does not know a song's place in the set, so two closers count as avoiding each other.`
    : `No song is missing that chance would expect at least ${state.data.notes.min_expected_avoided} times.`, [["song", name]]));
  for (const [b, expected] of avoided) {
    const tr = html("tr", null, never);
    const cell = html("td", null, tr);
    cell.append(walkLink(b));
    html("td", `chance expects ${expected.toFixed(1)}, seen 0`, tr, "muted");
  }
  const trail = document.getElementById("trail");
  trail.replaceChildren(...(state.trail.length > 1 ? ["Walk: ", ...spaced(state.trail.map(walkLink), " → ")] : []));
  for (const b of document.querySelectorAll("[data-order]")) b.setAttribute("aria-pressed", String(b.dataset.order === state.order));
  const n = state.data.notes;
  document.getElementById("notes").textContent =
    `${state.view.shows} shows with a setlist, ${state.yFrom} to ${state.yTo}. A set break is not a transition; ${n.segments.join(", ")} are skipped and marked "via segment". ` +
    `Segue share comes from sources that record segues; a few shows come from sources that do not, so shares are slightly low. ` +
    `"× chance" is observed against the null; patterns here are observed, not tested.`;
  drawChain();
}

// A song's name as a link that walks to it: ?song= is its address on this page. A row whose name
// matched no song has no page and no address that would last, and still walks.
function walkLink(i) {
  return hereLink(`?song=${encodeURIComponent(state.data.songs[i])}`, state.data.songs[i], () => {
    walk(i);
    keepInAddress("song", state.data.songs[i]);
    // Walking from further down the page brings the song's neighbours into view.
    const heading = document.getElementById("before-h");
    if (heading.getBoundingClientRect().top < 0) heading.scrollIntoView({ behavior: "smooth", block: "start" });
  });
}

function walk(song) {
  state.song = song;
  state.trail = [...state.trail, song].slice(-8);
  document.getElementById("pick").value = state.data.songs[song];
  draw();
}

// The likeliest chain from one song to another: the path that maximises the product of
// P(next given current), using transitions seen at least twice, at most MAX_STEPS long.
const MAX_STEPS = 10, MIN_SEEN = 2;
function chain(from, to) {
  const out = new Map();
  for (const [a, edges] of state.from) out.set(a, edges.reduce((n, e) => n + e.count, 0));
  let best = new Map([[from, { cost: 0, path: [from] }]]);
  let found = null;
  for (let step = 0; step < MAX_STEPS; step++) {
    const next = new Map();
    for (const [a, here] of best) {
      if (a === to) continue;
      for (const e of state.from.get(a) || []) {
        if (e.count < MIN_SEEN || e.b <= END || here.path.includes(e.b)) continue;
        const cost = here.cost - Math.log2(e.count / out.get(a));
        const had = next.get(e.b);
        if (!had || cost < had.cost) next.set(e.b, { cost, path: [...here.path, e.b] });
      }
    }
    const reached = next.get(to);
    if (reached && (!found || reached.cost < found.cost)) found = reached;
    best = next;
  }
  return found;
}

function drawChain() {
  const box = document.getElementById("chain");
  const to = state.to;
  if (to === null) return;
  box.replaceChildren();
  if (to === state.song) { box.textContent = "Pick a different song to see a chain."; return; }
  const found = chain(state.song, to);
  if (!found) {
    box.textContent = `No chain of up to ${MAX_STEPS} steps, each seen at least ${MIN_SEEN} times, leads from ${state.data.songs[state.song]} to ${state.data.songs[to]}.`;
    return;
  }
  found.path.forEach((i, k) => {
    box.append(walkLink(i));
    if (k < found.path.length - 1) box.append(" → ");
  });
  box.append(` (${found.path.length - 1} ${found.path.length === 2 ? "step" : "steps"}; about 1 in ${Math.round(2 ** found.cost).toLocaleString()} for a random walk from the first song to take exactly this route)`);
}

function drawTypical() {
  const t = state.data.typical;
  const n = state.data.notes;
  document.getElementById("typical-note").textContent =
    `For each year, the show of at least ${n.typical_min_songs} songs whose song-to-song steps were likeliest given that year's other shows. Open a show's setlist to walk from it. A year with few shows has a weak model.`;
  const body = document.getElementById("typical");
  body.replaceChildren();
  for (const [year, s] of Object.entries(t)) {
    const tr = html("tr", null, body);
    html("td", null, tr).append(yearLink(year));
    const cell = html("td", null, tr);
    html("div", null, cell, "names").append(showLink(s.date, s.n), ` · ${s.venue}${s.place ? ", " : ""}`, ...placeNodes(s.place));
    const detail = html("details", null, cell);
    html("summary", "Setlist", detail);
    const byName = (name) => { const i = state.data.songs.indexOf(name); return i > END ? walkLink(i) : name; };
    for (const [label, songs] of s.sets) html("div", `${label}: `, detail, "names").append(...spaced(songs.map(byName), ", "));
    html("td", String(s.shows_that_year), tr, "num");
  }
}

async function main() {
  try {
    const res = await fetch("data/transitions.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  const list = document.getElementById("song-list");
  const byName = new Map();
  state.data.songs.forEach((name, i) => {
    if (i <= END) return;
    byName.set(name.toLowerCase(), i);
    const o = document.createElement("option");
    o.value = name;
    list.appendChild(o);
  });
  const pick = document.getElementById("pick");
  pick.onchange = () => {
    const i = byName.get(pick.value.trim().toLowerCase());
    if (i !== undefined) { state.trail = []; walk(i); keepInAddress("song", state.data.songs[i]); }
  };
  for (const b of document.querySelectorAll("[data-order]")) b.onclick = () => { state.order = b.dataset.order; draw(); };
  // The window of years, kept in the address (?from=&to=) without adding history entries.
  const years = state.data.years;
  const params = new URL(location.href).searchParams;
  const asYear = (v, fallback) => (years.includes(+v) ? +v : fallback);
  state.yFrom = asYear(params.get("from"), years[0]);
  state.yTo = asYear(params.get("to"), years[years.length - 1]);
  if (state.yFrom > state.yTo) [state.yFrom, state.yTo] = [state.yTo, state.yFrom];
  const yFrom = document.getElementById("y-from"), yTo = document.getElementById("y-to");
  for (const sel of [yFrom, yTo]) for (const y of years) html("option", String(y), sel).value = String(y);
  yFrom.value = String(state.yFrom);
  yTo.value = String(state.yTo);
  const setWindow = () => {
    state.yFrom = +yFrom.value;
    state.yTo = +yTo.value;
    if (state.yFrom > state.yTo) { [state.yFrom, state.yTo] = [state.yTo, state.yFrom]; yFrom.value = String(state.yFrom); yTo.value = String(state.yTo); }
    const url = new URL(location.href);
    if (state.yFrom === years[0]) url.searchParams.delete("from"); else url.searchParams.set("from", state.yFrom);
    if (state.yTo === years[years.length - 1]) url.searchParams.delete("to"); else url.searchParams.set("to", state.yTo);
    history.replaceState(null, "", url);
    index();
    draw();
  };
  yFrom.onchange = setWindow;
  yTo.onchange = setWindow;
  index();
  const to = document.getElementById("to");
  to.onchange = () => {
    const i = byName.get(to.value.trim().toLowerCase());
    if (i !== undefined) { state.to = i; drawChain(); }
  };
  drawTypical();
  // Start on the song in the address, or the most played one.
  const sw = state.view.showsWith;
  const busiest = sw.reduce((best, n, i) => (i > END && n > sw[best] ? i : best), END + 1);
  const asked = state.data.songs.indexOf(askedFor("song"));
  walk(asked > END ? asked : busiest);
}

main();
