// Affinity: a clustered matrix of song pairs coloured by co-occurrence deviation.
// Reads data/affinity.json, built by `python -m src.main site`.
"use strict";

const LIST = 15;
const LABEL_W = 150;
const state = { data: null, window: "All years", noSegues: false, cells: null, layout: null };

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

// Every pair of the window with its observed and expected shows and deviation.
function pairs() {
  const w = state.data.windows[state.window];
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
  const w = state.data.windows[state.window];
  const n = w.songs.length;
  document.getElementById("matrix-sub").textContent = `Shows together against chance (standardised difference), pairs of the ${n} most played songs, ${state.window === "All years" ? "all years" : state.window}`;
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
  const w = state.data.windows[state.window];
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
    const w = state.data.windows[state.window];
    for (const p of sorted.slice(0, LIST)) {
      const tr = html("tr", null, body);
      html("td", `${w.songs[p.i]} + ${w.songs[p.j]}`, tr);
      html("td", `${p.observed} ${p.observed === 1 ? "show" : "shows"}; chance ${p.expected.toFixed(1)}`, tr, "muted");
    }
  }
}

function render() {
  const box = document.getElementById("windows");
  box.replaceChildren();
  const order = ["All years", ...Object.keys(state.data.windows).filter((k) => k !== "All years").sort()];
  for (const label of order) {
    const b = html("button", label, box);
    b.type = "button";
    b.setAttribute("aria-pressed", String(label === state.window));
    b.onclick = () => { state.window = label; render(); };
  }
  draw();
  lists();
  const w = state.data.windows[state.window];
  const n = state.data.notes;
  document.getElementById("segue-label").textContent = `Leave out pairs that segue (${w.segue_linked.length} here)`;
  document.getElementById("notes").textContent =
    `${w.shows} shows in this window; the ${w.songs.length} songs with most shows. A pair counts once per show. Chance keeps each song's number of shows and places them at random: ` +
    `expected = shows of one times shows of the other divided by all shows. Colour is (observed minus expected) over the square root of expected. ` +
    `The repertoire changed over time, so songs from different years look apart for that reason alone; this is strongest in "All years", where most of the "most apart" pairs belong to different eras. Pick a decade to see pairs that kept apart while both were in rotation. ` +
    `A pair segues when one ran straight into the other in at least ${Math.round(n.segue_share * 100)}% of its shows together. Counts are observed, not tested.`;
}

async function main() {
  try {
    const res = await fetch("data/affinity.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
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
  document.getElementById("no-segues").onchange = (e) => { state.noSegues = e.target.checked; render(); };
  render();
  let pending = null;
  window.addEventListener("resize", () => { clearTimeout(pending); pending = setTimeout(render, 150); });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", render);
}

main();
