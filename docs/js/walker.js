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

function index() {
  state.into = new Map();
  state.from = new Map();
  for (const [a, b, count, segues, via, expected] of state.data.edges) {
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
    const b = html("button", state.data.songs[other], name, "link");
    b.type = "button";
    b.onclick = () => walk(other);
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
  document.getElementById("before-h").textContent = `Comes before ${name}`;
  document.getElementById("after-h").textContent = `${name} goes to`;
  for (const [id, edges, side] of [["before", before, "a"], ["after", after, "b"]]) {
    const body = document.getElementById(id);
    body.replaceChildren();
    const shown = ordered(edges);
    if (!shown.length) html("td", "None with a count of at least 3.", html("tr", null, body), "muted");
    for (const e of shown) row(body, e, e[side], max, true);
  }
  const never = document.getElementById("never");
  never.replaceChildren();
  const avoided = (state.data.avoided[String(s)] || []).slice(0, LIST);
  document.getElementById("never-h").textContent = `${name} never goes to`;
  document.getElementById("never-note").textContent = avoided.length
    ? `Songs never played straight after ${name}, although chance would expect at least ${state.data.notes.min_expected_avoided}. Chance here does not know a song's place in the set, so two closers count as avoiding each other.`
    : `No song is missing that chance would expect at least ${state.data.notes.min_expected_avoided} times.`;
  for (const [b, expected] of avoided) {
    const tr = html("tr", null, never);
    const cell = html("td", null, tr);
    const btn = html("button", state.data.songs[b], cell, "link");
    btn.type = "button";
    btn.onclick = () => walk(b);
    html("td", `chance expects ${expected.toFixed(1)}, seen 0`, tr, "muted");
  }
  const trail = document.getElementById("trail");
  trail.textContent = state.trail.length > 1 ? `Walk: ${state.trail.map((i) => state.data.songs[i]).join(" → ")}` : "";
  for (const b of document.querySelectorAll("[data-order]")) b.setAttribute("aria-pressed", String(b.dataset.order === state.order));
  const n = state.data.notes;
  document.getElementById("notes").textContent =
    `${n.shows_with_setlist} shows with a setlist. A set break is not a transition; ${n.segments.join(", ")} are skipped and marked "via segment". ` +
    `Segue share comes from sources that record segues; a few shows come from sources that do not, so shares are slightly low. ` +
    `"× chance" is observed against the null; patterns here are observed, not tested.`;
  drawChain();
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
    const b = html("button", state.data.songs[i], box, "link");
    b.type = "button";
    b.onclick = () => walk(i);
    if (k < found.path.length - 1) box.append(" → ");
  });
  box.append(` (${found.path.length - 1} ${found.path.length === 2 ? "step" : "steps"}; about 1 in ${Math.round(2 ** found.cost).toLocaleString()} for a random walk from the first song to take exactly this route)`);
}

function drawTypical() {
  const t = state.data.typical;
  const n = state.data.notes;
  document.getElementById("typical-note").textContent =
    `For each year, the show of at least ${n.typical_min_songs} songs whose song-to-song steps were likeliest given that year's other shows. Tap a year for its setlist. A year with few shows has a weak model.`;
  const body = document.getElementById("typical");
  body.replaceChildren();
  for (const [year, s] of Object.entries(t)) {
    const tr = html("tr", null, body, "pick");
    tr.tabIndex = 0;
    html("td", year, tr);
    const cell = html("td", `${s.date} · ${s.venue}${s.place ? ", " + s.place : ""}`, tr);
    html("td", String(s.shows_that_year), tr, "num");
    const detail = html("div", null, cell, "muted");
    detail.hidden = true;
    for (const [label, songs] of s.sets) html("div", `${label}: ${songs.join(", ")}`, detail);
    const toggle = () => { detail.hidden = !detail.hidden; };
    tr.onclick = toggle;
    tr.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } };
  }
}

async function main() {
  try {
    const res = await fetch("data/transitions.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  index();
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
    if (i !== undefined) { state.trail = []; walk(i); }
  };
  for (const b of document.querySelectorAll("[data-order]")) b.onclick = () => { state.order = b.dataset.order; draw(); };
  const to = document.getElementById("to");
  to.onchange = () => {
    const i = byName.get(to.value.trim().toLowerCase());
    if (i !== undefined) { state.to = i; drawChain(); }
  };
  drawTypical();
  // Start on the most played song.
  const busiest = state.data.shows_with.reduce((best, n, i) => (i > END && n > state.data.shows_with[best] ? i : best), END + 1);
  walk(busiest);
}

main();
