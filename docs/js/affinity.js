// Affinity: a clustered matrix of song pairs coloured by co-occurrence deviation.
// Reads data/affinity.json, built by `python -m src.main site`.
"use strict";

const LIST = 15;
const LABEL_W = 150;
const state = { data: null, yFrom: null, yTo: null, w: null, noSegues: false, cells: null, layout: null };

function html(tag, text, parent, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (cls) node.className = cls;
  if (parent) parent.appendChild(node);
  return node;
}

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function rgb(hex) {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

// The matrix for the chosen years (W-0138), built the way src/affinity.py builds it: the
// songs with most shows, pairs counted once per show, rows in average-linkage order on 1 - phi.
function build(lo, hi) {
  const cat = state.data.catalogue, top = state.data.notes.songs, share = state.data.notes.segue_share;
  const shows = cat.shows.filter(([y]) => y >= lo && y <= hi);
  const N = shows.length;
  const per = new Map();
  for (const [, songs] of shows) for (const s of songs) per.set(s, (per.get(s) || 0) + 1);
  const chosen = [...per.keys()].sort((a, b) => per.get(b) - per.get(a) || a - b).slice(0, top);
  const keep = new Set(chosen);
  const pairCount = new Map(), linked = new Map();
  const key = (a, b) => (a < b ? a * 1e5 + b : b * 1e5 + a);
  for (const [, songs, segues] of shows) {
    const here = songs.filter((s) => keep.has(s));
    for (let x = 0; x < here.length; x++) for (let y = x + 1; y < here.length; y++) {
      const k = key(here[x], here[y]);
      pairCount.set(k, (pairCount.get(k) || 0) + 1);
    }
    for (const [a, b] of segues) if (keep.has(a) && keep.has(b)) linked.set(key(a, b), (linked.get(key(a, b)) || 0) + 1);
  }
  const dist = new Map();
  for (const a of chosen) for (const b of chosen) {
    if (a >= b) continue;
    const na = per.get(a), nb = per.get(b), nab = pairCount.get(key(a, b)) || 0;
    const den = Math.sqrt(na * (N - na) * nb * (N - nb));
    dist.set(key(a, b), 1 - (den ? (N * nab - na * nb) / den : 0));
  }
  const items = [...chosen].sort((a, b) => a - b);
  const clusters = new Map(items.map((s, i) => [i, [[s], [s]]]));
  const between = (a, b) => {
    let t = 0;
    for (const x of a) for (const y of b) t += dist.get(key(x, y));
    return t / (a.length * b.length);
  };
  while (clusters.size > 1) {
    const ids = [...clusters.keys()].sort((a, b) => a - b);
    let best = null;
    for (let p = 0; p < ids.length; p++) for (let q = p + 1; q < ids.length; q++) {
      const A = clusters.get(ids[p]), B = clusters.get(ids[q]);
      const c = [between(A[0], B[0]), Math.min(...A[0]), Math.min(...B[0])];
      if (!best || c[0] < best[0] || (c[0] === best[0] && (c[1] < best[1] || (c[1] === best[1] && c[2] < best[2])))) best = [...c, ids[p], ids[q]];
    }
    const [, , , i, j] = best;
    const left = clusters.get(i), right = clusters.get(j);
    clusters.delete(i); clusters.delete(j);
    const next = (clusters.size ? Math.max(...clusters.keys()) : -1) + items.length + 1;
    clusters.set(next, [[...left[0], ...right[0]], [...left[1], ...right[1]]]);
  }
  const order = chosen.length ? [...clusters.values()][0][1] : [];
  const together = [], segue_linked = [];
  for (let i = 0; i < order.length; i++) for (let j = i + 1; j < order.length; j++) {
    const k = key(order[i], order[j]), n = pairCount.get(k) || 0;
    together.push(n);
    if (n && (linked.get(k) || 0) >= share * n) segue_linked.push([i, j]);
  }
  return { songs: order.map((s) => cat.songs[s]), shows: N, counts: order.map((s) => per.get(s)), together, segue_linked };
}

// Every pair of the window with its observed and expected shows and deviation.
function pairs() {
  const w = state.w;
  const n = w.songs.length;
  const linked = new Set(w.segue_linked.map(([i, j]) => `${i},${j}`));
  const out = [];
  let k = 0;
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      const observed = w.together[k++];
      const expected = (w.counts[i] * w.counts[j]) / w.shows;
      const segue = linked.has(`${i},${j}`);
      out.push({ i, j, observed, expected, segue, dev: (observed - expected) / Math.sqrt(expected) });
    }
  }
  return out;
}

function visible(p) {
  return !(state.noSegues && p.segue);
}

function draw() {
  const w = state.w;
  const n = w.songs.length;
  document.getElementById("matrix-sub").textContent = `Shows together against chance (standardised difference), pairs of the ${n} most played songs, ${state.yFrom === state.yTo ? state.yFrom : `${state.yFrom} to ${state.yTo}`}`;
  const canvas = document.getElementById("matrix");
  const width = Math.round(canvas.parentElement.clientWidth);
  const labels = width >= 700;
  const left = labels ? LABEL_W : 0;
  const cell = Math.max(2, Math.floor((width - left) / n));
  const size = left + cell * n, tall = cell * n;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = size * ratio;
  canvas.height = tall * ratio;
  canvas.style.width = `${size}px`;
  canvas.style.height = `${tall}px`;
  const ctx = canvas.getContext("2d");
  ctx.scale(ratio, ratio);
  ctx.fillStyle = cssVar("--surface-1");
  ctx.fillRect(0, 0, size, tall);
  const all = pairs();
  state.cells = new Map(all.map((p) => [`${p.i},${p.j}`, p]));
  // Colour saturates at the 98th percentile of |deviation| in this window.
  const mags = all.filter(visible).map((p) => Math.abs(p.dev)).sort((a, b) => a - b);
  const cap = Math.max(1, mags[Math.floor(mags.length * 0.98)] || 1);
  state.cap = cap;
  const mid = rgb(cssVar("--grid")), pos = rgb(cssVar("--series-1")), neg = rgb(cssVar("--series-2"));
  for (const p of all) {
    if (!visible(p)) continue;
    const t = Math.min(1, Math.abs(p.dev) / cap);
    const to = p.dev >= 0 ? pos : neg;
    ctx.fillStyle = `rgb(${mid.map((m, c) => Math.round(m + (to[c] - m) * t)).join(",")})`;
    ctx.fillRect(left + p.j * cell, p.i * cell, cell, cell);
    ctx.fillRect(left + p.i * cell, p.j * cell, cell, cell);
  }
  if (labels) {
    ctx.fillStyle = cssVar("--text-secondary");
    ctx.font = `${Math.min(11, cell)}px system-ui, sans-serif`;
    ctx.textBaseline = "middle";
    if (cell >= 6) w.songs.forEach((name, i) => ctx.fillText(name.slice(0, 22), 2, i * cell + cell / 2));
  }
  state.layout = { left, cell, n };
  drawKey(cap);
}

function drawKey(cap) {
  const key = document.getElementById("key");
  key.replaceChildren();
  for (const [label, color] of [[`together, ${cap.toFixed(1)} or more`, "--series-1"], ["as chance gives", "--grid"], [`apart, ${cap.toFixed(1)} or more`, "--series-2"]]) {
    const item = html("span", null, key);
    html("i", null, item).style.background = `var(${color})`;
    item.append(label);
  }
}

function describe(p) {
  const w = state.w;
  return `${w.songs[p.i]} and ${w.songs[p.j]}: in ${p.observed} shows together, chance gives ${p.expected.toFixed(1)}${p.segue ? "; mostly segued" : ""}`;
}

function hit(evt) {
  const { left, cell, n } = state.layout;
  const box = evt.target.getBoundingClientRect();
  const col = Math.floor((evt.clientX - box.left - left) / cell);
  const row = Math.floor((evt.clientY - box.top) / cell);
  if (col < 0 || row < 0 || col >= n || row >= n || col === row) return null;
  return state.cells.get(`${Math.min(row, col)},${Math.max(row, col)}`);
}

function lists() {
  const visibleAll = pairs().filter(visible);
  for (const [id, sorted] of [
    ["together", [...visibleAll].sort((a, b) => b.dev - a.dev)],
    ["apart", [...visibleAll].sort((a, b) => a.dev - b.dev)],
  ]) {
    const body = document.getElementById(id);
    body.replaceChildren();
    const w = state.w;
    for (const p of sorted.slice(0, LIST)) {
      const tr = html("tr", null, body);
      html("td", null, tr, "names").append(songLink(w.songs[p.i]), " + ", songLink(w.songs[p.j]));
      html("td", `${p.observed} ${p.observed === 1 ? "show" : "shows"}; chance ${p.expected.toFixed(1)}`, tr, "muted");
    }
  }
}

function render() {
  draw();
  lists();
  const w = state.w;
  const n = state.data.notes;
  document.getElementById("segue-label").textContent = `Leave out pairs that segue (${w.segue_linked.length} here)`;
  document.getElementById("notes").textContent =
    `${w.shows} shows in this window; the ${w.songs.length} songs with most shows. A pair counts once per show. Chance keeps each song's number of shows and places them at random: ` +
    `expected = shows of one times shows of the other divided by all shows. Colour is (observed minus expected) over the square root of expected. ` +
    `The repertoire changed over time, so songs from different years look apart for that reason alone; this is strongest over all the years, where most of the "most apart" pairs belong to different eras. Pick a few years to see pairs that kept apart while both were in rotation. ` +
    `A pair segues when one ran straight into the other in at least ${Math.round(n.segue_share * 100)}% of its shows together. Counts are observed, not tested.`;
}

async function main() {
  try {
    const res = await fetch("data/affinity.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  const canvas = document.getElementById("matrix");
  const tip = document.getElementById("tip");
  canvas.onpointermove = (evt) => {
    const p = hit(evt);
    if (!p || !visible(p)) { tip.style.display = "none"; return; }
    tip.textContent = describe(p);
    const box = canvas.getBoundingClientRect();
    tip.style.left = `${Math.min(evt.clientX - box.left + 12, box.width - 260)}px`;
    tip.style.top = `${evt.clientY - box.top + 12}px`;
    tip.style.display = "block";
  };
  canvas.onclick = canvas.onpointermove; // a tap on a phone shows the pair too
  canvas.onpointerleave = (e) => { if (e.pointerType === "mouse") tip.style.display = "none"; };
  // The window of years, kept in the address (?from=&to=) without adding history entries.
  const years = [...new Set(state.data.catalogue.shows.map(([y]) => y))].sort((a, b) => a - b);
  const params = new URL(location.href).searchParams;
  const asYear = (v, fallback) => (years.includes(+v) ? +v : fallback);
  state.yFrom = asYear(params.get("from"), years[0]);
  state.yTo = asYear(params.get("to"), years[years.length - 1]);
  if (state.yFrom > state.yTo) [state.yFrom, state.yTo] = [state.yTo, state.yFrom];
  const yFrom = document.getElementById("y-from"), yTo = document.getElementById("y-to");
  for (const sel of [yFrom, yTo]) for (const y of years) html("option", String(y), sel).value = String(y);
  yFrom.value = String(state.yFrom);
  yTo.value = String(state.yTo);
  state.w = build(state.yFrom, state.yTo);
  const setWindow = () => {
    state.yFrom = +yFrom.value;
    state.yTo = +yTo.value;
    if (state.yFrom > state.yTo) { [state.yFrom, state.yTo] = [state.yTo, state.yFrom]; yFrom.value = String(state.yFrom); yTo.value = String(state.yTo); }
    const url = new URL(location.href);
    if (state.yFrom === years[0]) url.searchParams.delete("from"); else url.searchParams.set("from", state.yFrom);
    if (state.yTo === years[years.length - 1]) url.searchParams.delete("to"); else url.searchParams.set("to", state.yTo);
    history.replaceState(null, "", url);
    state.w = build(state.yFrom, state.yTo);
    tip.style.display = "none";
    render();
  };
  yFrom.onchange = setWindow;
  yTo.onchange = setWindow;
  document.getElementById("no-segues").onchange = (e) => { state.noSegues = e.target.checked; render(); };
  render();
  let pending = null;
  window.addEventListener("resize", () => { clearTimeout(pending); pending = setTimeout(render, 150); });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", render);
}

main();
