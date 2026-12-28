// Runs: repeats within multi-night runs at one venue against chance.
// Reads data/runs.json, built by `python -m src.main site`.
"use strict";

const SVG_NS = "http://www.w3.org/2000/svg";
const state = { data: null, picked: null };

function el(name, attrs = {}, parent = null) {
  const node = document.createElementNS(SVG_NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (parent) parent.appendChild(node);
  return node;
}

function html(tag, text, parent, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (cls) node.className = cls;
  if (parent) parent.appendChild(node);
  return node;
}

const nightsOf = (r) => new Set(r.dates).size;

function label(r) {
  return `${r.dates[0]} to ${r.dates[r.dates.length - 1]}, ${r.venue}`;
}

function describe(r) {
  const box = document.getElementById("picked");
  box.replaceChildren();
  const first = [r.dates[0], r.numbers[0]], last = [r.dates.at(-1), r.numbers.at(-1)];
  html("strong", null, box).append(showLink(...first), " to ", showLink(...last), `, ${r.venue}`);
  box.append(`: ${nightsOf(r)} nights${nightsOf(r) < r.dates.length ? ` (${r.dates.length} shows)` : ""}, ${r.songs} different songs, ${r.repeated.length} repeated where chance gives ${r.expected.toFixed(1)}. `);
  if (r.repeated.length) box.append("Repeated: ", ...spaced(r.repeated.map(songLink), ", "), ".");
  const nights = html("div", null, box, "muted");
  nights.append(...spaced(r.dates.map((d, i) => showLink(d, r.numbers[i])), " · "));
}

// A run's address on this page: its first show.
const runId = (r) => showId(r.dates[0], r.numbers[0]);

function choose(r) {
  state.picked = r;
  history.replaceState(null, "", `#${runId(r)}`);
  drawPlot();
  describe(r);
}

function drawDecades() {
  const body = document.getElementById("decades");
  body.replaceChildren();
  const by = new Map();
  for (const r of state.data.runs) {
    const d = `${r.dates[0].slice(0, 3)}0s`;
    if (!by.has(d)) by.set(d, { n: 0, obs: 0, exp: 0 });
    const t = by.get(d);
    t.n += 1; t.obs += r.repeated.length; t.exp += r.expected;
  }
  for (const [d, t] of [...by].sort()) {
    const tr = html("tr", null, body);
    html("td", d, tr);
    html("td", t.n, tr, "num");
    html("td", t.obs, tr, "num");
    html("td", Math.round(t.exp), tr, "num");
    html("td", `${Math.round((t.obs / t.exp) * 100)}% of chance`, tr, "muted");
  }
}

function drawPlot() {
  const svg = document.getElementById("plot");
  const runs = state.data.runs.filter((r) => r.expected > 0);
  const W = Math.max(320, Math.round(svg.parentElement.clientWidth)), H = 300;
  const M = { top: 12, right: 10, bottom: 26, left: 52 };
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  const day = (d) => Date.UTC(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10));
  const t0 = Date.UTC(1965, 0, 1), t1 = Date.UTC(1996, 0, 1);
  const ratio = (r) => Math.min(3, r.repeated.length / r.expected);
  const x = (d) => M.left + ((day(d) - t0) / (t1 - t0)) * (W - M.left - M.right);
  const y = (v) => H - M.bottom - (v / 3) * (H - M.top - M.bottom);
  const axis = el("g", { class: "axis" }, svg), grid = el("g", { class: "grid" }, svg);
  for (const v of [0, 1, 2, 3]) {
    el("line", { x1: M.left, x2: W - M.right, y1: y(v), y2: y(v) }, grid);
    el("text", { x: M.left - 6, y: y(v) + 4, "text-anchor": "end" }, axis).textContent = v === 3 ? "300%+" : `${v * 100}%`;
  }
  for (let yr = 1965; yr <= 1995; yr += 5) el("text", { x: x(`${yr}-01-01`), y: H - 8, "text-anchor": "middle" }, axis).textContent = yr;
  el("line", { x1: M.left, x2: W - M.right, y1: y(1), y2: y(1), stroke: "var(--text-secondary)", "stroke-dasharray": "4 3" }, svg);
  const points = runs.map((r) => {
    const px = x(r.dates[0]), py = y(ratio(r)), on = r === state.picked;
    el("circle", { cx: px, cy: py, r: on ? 6 : 3 + Math.min(3, nightsOf(r) / 3), fill: on ? "var(--series-2)" : "var(--series-1)", "fill-opacity": on ? 1 : 0.6, stroke: "var(--surface-1)", "stroke-width": 1 }, svg);
    return { r, px, py };
  });
  const sel = points.find((p) => p.r === state.picked);
  if (sel) {
    const name = `${sel.r.dates[0]}, ${sel.r.venue}`;
    markSelected(svg, { cx: sel.px, cy: sel.py, r: 6, fill: "var(--series-2)" }, name.length > 32 ? `${name.slice(0, 31)}…` : name, W, H);
  }
  svg.onclick = (evt) => {
    const box = svg.getBoundingClientRect();
    const sx = ((evt.clientX - box.left) / box.width) * W, sy = ((evt.clientY - box.top) / box.height) * H;
    let best = null, bd = Infinity;
    for (const p of points) { const d = (p.px - sx) ** 2 + (p.py - sy) ** 2; if (d < bd) { bd = d; best = p; } }
    if (best && bd <= (20 * (W / box.width)) ** 2) choose(best.r);
  };
  svg.setAttribute("aria-label", `${runs.length} runs: songs repeated as a share of chance, by date`);
}

function drawLongest() {
  const body = document.getElementById("longest");
  body.replaceChildren();
  const rows = [...state.data.runs].sort((a, b) => nightsOf(b) - nightsOf(a) || a.dates[0].localeCompare(b.dates[0])).slice(0, 20);
  for (const r of rows) {
    const tr = html("tr", null, body);
    html("td", null, tr).append(hereLink(`#${runId(r)}`, label(r), () => {
      choose(r);
      // The chart comes into view with the run marked; its description sits just below it.
      document.getElementById("plot").scrollIntoView({ behavior: "smooth", block: "start" });
    }));
    html("td", nightsOf(r), tr, "num");
    html("td", r.repeated.length, tr, "num");
    html("td", r.expected.toFixed(1), tr, "num");
  }
}

async function main() {
  try {
    const res = await fetch("data/runs.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  drawDecades();
  const asked = state.data.runs.find((r) => runId(r) === location.hash.slice(1));
  if (asked) choose(asked); else drawPlot();
  drawLongest();
  window.addEventListener("resize", () => drawPlot());
  const n = state.data.notes;
  document.getElementById("notes").textContent =
    `${state.data.runs.length} runs: two or more shows in a row at the same venue name, each within ${n.max_gap} days of the one before. ` +
    `A run needs two or more dates; an early and a late show on one date are two shows of one night. A song is repeated when it is played in two or more shows of the run. Chance takes each song's share of the shows within ${n.months} months either side (not the run itself) and treats the shows as independent; ` +
    `it ignores that a long run must repeat some songs, and venue names that differ for one venue split a run. Observed against this null, not a significance test.`;
}

main();
