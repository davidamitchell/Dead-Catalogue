// Turnover: the repertoire as a whole over time. Reads data/turnover.json,
// built by `python -m src.main site`.
"use strict";

const SVG_NS = "http://www.w3.org/2000/svg";
const state = { data: null, riverBy: new URL(location.href).searchParams.get("river") === "share" ? "share" : "activity" };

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

// One small line chart with its own axis: x is the year, y runs from 0 to the max.
function lineChart(box, title, points, format, sub) {
  // A chart of a measure the glossary explains is headed by a link to it.
  const entry = MEASURES.find((m) => m.name === title);
  html("h3", null, box).append(entry ? measureLink(entry.id, title) : title);
  if (sub) html("p", sub, box, "chart-sub");
  const W = Math.max(300, Math.round(box.clientWidth || 300)), H = 180;
  const M = { top: 10, right: 12, bottom: 24, left: 40 };
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": title }, box);
  const years = points.map((p) => p[0]);
  const yMax = Math.max(...points.map((p) => p[1]));
  const x = (y) => M.left + ((y - years[0]) / (years[years.length - 1] - years[0])) * (W - M.left - M.right);
  const y = (v) => H - M.bottom - (v / yMax) * (H - M.top - M.bottom);
  const axis = el("g", { class: "axis" }, svg);
  const grid = el("g", { class: "grid" }, svg);
  for (const f of [0, 0.5, 1]) {
    el("line", { x1: M.left, x2: W - M.right, y1: y(yMax * f), y2: y(yMax * f) }, grid);
    el("text", { x: M.left - 6, y: y(yMax * f) + 4, "text-anchor": "end" }, axis).textContent = format(yMax * f);
  }
  for (let yr = Math.ceil(years[0] / 10) * 10; yr <= years[years.length - 1]; yr += 10) {
    el("text", { x: x(yr), y: H - 6, "text-anchor": "middle" }, axis).textContent = yr;
  }
  el("path", {
    // A missing year (left out for too few shows) breaks the line rather than bridging it.
    d: points.map((p, i) => `${i && p[0] === points[i - 1][0] + 1 ? "L" : "M"}${x(p[0]).toFixed(1)},${y(p[1]).toFixed(1)}`).join(""),
    fill: "none", stroke: "var(--series-1)", "stroke-width": 2,
  }, svg);
  for (const p of points) {
    const dot = el("circle", { cx: x(p[0]), cy: y(p[1]), r: 4, fill: "var(--series-1)", stroke: "var(--surface-1)", "stroke-width": 2 }, svg);
    el("title", {}, dot).textContent = `${p[0]}: ${format(p[1])}`;
  }
}

function drawFootprint() {
  const box = document.getElementById("footprint");
  box.replaceChildren();
  const f = state.data.footprint;
  const small = state.data.notes.small_year;
  // Years with too few shows to compare are left out of the charts and marked in the table.
  const big = f.filter((r) => r[4] >= small);
  // Lay out all three boxes before measuring, so each is drawn at its own width.
  const span = `${big[0][0]} to ${big[big.length - 1][0]}`;
  document.getElementById("footprint-sub").textContent = `Years with fewer than ${small} shows are left out`;
  const boxes = [0, 1, 2].map(() => html("section", null, box, "chart"));
  lineChart(boxes[0], `Different songs in ${small} shows`, big.map((r) => [r[0], r[5]]), (v) => Math.round(v), `Different songs expected in ${small} shows (count), by year, ${span}`);
  lineChart(boxes[1], "Effective number of songs", big.map((r) => [r[0], r[2]]), (v) => Math.round(v), `Effective number of songs (count), by year, ${span}`);
  lineChart(boxes[2], "Changed from the year before", big.filter((r) => r[3] !== null).map((r) => [r[0], r[3]]), (v) => `${Math.round(v * 100)}%`, `Songs changed from the year before (%), by year, ${span}`);
  const body = document.getElementById("footprint-rows");
  body.replaceChildren();
  for (const [year, size, eff, turn, shows, sampled] of f) {
    const tr = html("tr", null, body, shows < small ? "muted" : "");
    html("td", null, tr).append(yearLink(year), shows < small ? ` (only ${shows} shows)` : "");
    html("td", shows, tr, "num");
    html("td", size, tr, "num");
    html("td", sampled === null ? "" : Math.round(sampled), tr, "num");
    html("td", eff, tr, "num");
    html("td", turn === null ? "" : `${Math.round(turn * 100)}%`, tr, "num");
  }
}

// The biggest songs as stacked bands of each year's song appearances, in debut order from
// the bottom, the rest as one "other" band on top. One hue, two tones alternating, so the
// bands read as a river; names show on hover or tap, and the biggest are labelled.
function drawRiver() {
  const svg = document.getElementById("river");
  const { years } = state.data;
  // The river by share of plays or by decayed activity (W-0131): a setting kept in the address.
  const act = state.data.river.activity;
  const byActivity = state.riverBy === "activity" && act;
  const river = byActivity ? act : state.data.river;
  for (const b of document.querySelectorAll("#river-by button")) b.setAttribute("aria-pressed", String(b.dataset.v === (byActivity ? "activity" : "share")));
  const W = Math.max(320, Math.round(svg.parentElement.clientWidth)), H = W < 600 ? 420 : 520;
  const M = { top: 8, right: 8, bottom: 24, left: 8 };
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  const x = (i) => M.left + (i / (years.length - 1)) * (W - M.left - M.right);
  const y = (v) => H - M.bottom - v * (H - M.top - M.bottom);
  const share = river.per_year.map((row) => row.map((n, i) => n / river.all_per_year[i]));
  const other = years.map((_, i) => 1 - share.reduce((t, row) => t + row[i], 0));
  const bands = [...share.map((row, k) => ({ name: river.songs[k], row })), { name: "Every other song", row: other }];
  const base = years.map(() => 0);
  const tip = document.getElementById("tip");
  const placed = [];
  bands.forEach((band, k) => {
    const top = base.map((b, i) => b + band.row[i]);
    const d = top.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("") +
      base.map((v, i) => [i, v]).reverse().map(([i, v]) => `L${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("") + "Z";
    const last = k === bands.length - 1;
    const path = el("path", {
      d, fill: last ? "var(--surface-2)" : "var(--series-1)", "fill-opacity": last ? 1 : k % 2 ? 0.55 : 0.85,
      stroke: "var(--surface-1)", "stroke-width": 1,
    }, svg);
    const peak = band.row.indexOf(Math.max(...band.row));
    path.onpointermove = (evt) => {
      const box = svg.getBoundingClientRect();
      const i = Math.round(((evt.clientX - box.left) / box.width * W - M.left) / (W - M.left - M.right) * (years.length - 1));
      tip.replaceChildren();
      html("strong", band.name, tip);
      html("div", `${years[i]}: ${Math.round(band.row[i] * 100)}% of ${byActivity ? "activity" : "song plays"}`, tip, "muted");
      tip.style.left = `${Math.min(evt.clientX - box.left + 12, box.width - 220)}px`;
      tip.style.top = `${evt.clientY - box.top + 12}px`;
      tip.style.display = "block";
    };
    const mid = (base[peak] + top[peak]) / 2;
    path.onclick = path.onpointermove; // a tap on a phone shows the name too
    // Label a band where it is thickest, only if the label fits and clears those placed.
    const half = band.name.length * 3.2;
    const lx = Math.min(Math.max(x(peak), half + 4), W - half - 4), ly = y(mid) + 4;
    const clear = placed.every((r) => Math.abs(r.y - ly) >= 13 || Math.abs(r.x - lx) >= r.half + half);
    if (!last && (top[peak] - base[peak]) * (H - M.top - M.bottom) >= 13 && clear) {
      el("text", { x: lx, y: ly, "text-anchor": "middle", class: "band-label" }, svg).textContent = band.name;
      placed.push({ x: lx, y: ly, half });
    }
    top.forEach((v, i) => { base[i] = v; });
  });
  svg.onpointerleave = (e) => { if (e.pointerType === "mouse") tip.style.display = "none"; };
  // Lineup changes: a dashed line at each, numbered to match the list under the chart.
  const yearX = (date) => {
    const yr = +date.slice(0, 4), frac = (+date.slice(5, 7) - 1) / 12;
    return M.left + ((yr + frac - years[0]) / (years[years.length - 1] - years[0])) * (W - M.left - M.right);
  };
  const list = document.getElementById("lineup");
  list.replaceChildren();
  // Close labels drop to the next free row so every change keeps its number.
  const rows = [];
  state.data.lineup.forEach(([date, joined, left], k) => {
    const lx = yearX(date);
    el("line", { x1: lx, x2: lx, y1: M.top + 14, y2: H - M.bottom, stroke: "var(--text-secondary)", "stroke-dasharray": "3 3" }, svg);
    let row = rows.findIndex((last) => lx - last >= 16);
    if (row < 0) { row = rows.length; rows.push(lx); } else rows[row] = lx;
    el("text", { x: lx, y: M.top + 10 + row * 12, "text-anchor": "middle", class: "band-label" }, svg).textContent = k + 1;
    const parts = [...joined.map((m) => [m, "joins"]), ...left.map((m) => [m, "leaves"])];
    html("li", null, list, "names").append(showLink(date), ": ", ...parts.flatMap(([m, did], i) => [personLink(m), ` ${did}${i < parts.length - 1 ? "; " : ""}`]));
  });
  const axis = el("g", { class: "axis" }, svg);
  years.forEach((yr, i) => {
    const end = i === 0 ? "start" : i === years.length - 1 ? "end" : "middle";
    if (yr % 5 === 0) el("text", { x: x(i), y: H - 6, "text-anchor": end }, axis).textContent = yr;
  });
  svg.setAttribute("aria-label", byActivity
    ? `Share of each year's activity held by the ${river.songs.length} most active songs`
    : `Share of each year's song plays taken by the ${river.songs.length} most played songs`);
  document.getElementById("river-sub").textContent = byActivity
    ? `Share of each year's activity (%), the ${river.songs.length} most active songs and every other song, ${years[0]} to ${years[years.length - 1]}; a play adds 1 and halves every ${Math.round(act.half_life_days)} days`
    : `Share of each year's song plays (%), the ${river.songs.length} most played songs and every other song, ${years[0]} to ${years[years.length - 1]}`;
  document.getElementById("river-note").replaceChildren(...linkedText(
    "Oldest songs at the bottom; the grey band on top is every other song. Tap a band, or press and hold, then drag, for its name. Dashed lines mark lineup changes (see Lineup).",
    [["page", "Lineup", "lineup.html"]]));
}

function drawSurvival() {
  const svg = document.getElementById("survival");
  const steps = state.data.survival;
  const W = Math.max(320, Math.round(svg.parentElement.clientWidth)), H = 260;
  const M = { top: 10, right: 12, bottom: 28, left: 40 };
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  const tMax = Math.ceil(steps[steps.length - 1][0]);
  const x = (t) => M.left + (t / tMax) * (W - M.left - M.right);
  const y = (s) => H - M.bottom - s * (H - M.top - M.bottom);
  const axis = el("g", { class: "axis" }, svg), grid = el("g", { class: "grid" }, svg);
  for (const s of [0, 0.25, 0.5, 0.75, 1]) {
    el("line", { x1: M.left, x2: W - M.right, y1: y(s), y2: y(s) }, grid);
    el("text", { x: M.left - 6, y: y(s) + 4, "text-anchor": "end" }, axis).textContent = `${s * 100}%`;
  }
  for (let t = 0; t <= tMax; t += 5) el("text", { x: x(t), y: H - 8, "text-anchor": "middle" }, axis).textContent = `${t} yr`;
  let d = `M${x(0)},${y(1)}`;
  for (const [t, s] of steps) d += `H${x(t).toFixed(1)}V${y(s).toFixed(1)}`;
  el("path", { d, fill: "none", stroke: "var(--series-1)", "stroke-width": 2 }, svg);
  const at = (t) => steps.filter((s) => s[0] <= t).pop()[1];
  svg.setAttribute("aria-label", "Share of songs still in rotation by years since debut");
  const ys = state.data.years;
  document.getElementById("survival-sub").textContent = `Share of songs still played (%), by years since debut, songs that debuted ${ys[0]} to ${ys[ys.length - 1]}`;
  const n = state.data.notes;
  document.getElementById("survival-note").textContent =
    `Of ${n.songs} songs, the share still being played a given number of years after its debut. ` +
    `${Math.round((1 - steps[1][1]) * 100)}% were played only on the day they debuted; ${Math.round(at(1) * 100)}% were still played a year on, ${Math.round(at(5) * 100)}% after 5 years, ${Math.round(at(20) * 100)}% after 20. ` +
    `A song still played in the last year of the data counts as not yet ended.`;
}

function drawGaps() {
  const { edges, counts } = state.data.gaps;
  const body = document.getElementById("gaps");
  body.replaceChildren();
  const max = Math.max(...counts);
  counts.forEach((n, i) => {
    const lo = edges[i], hi = edges[i + 1];
    const label = lo === 0 ? "next show" : hi === undefined ? `${lo} or more shows` : hi - lo === 1 ? `${lo} show` : `${lo} to ${hi - 1} shows`;
    const tr = html("tr", null, body);
    html("td", label, tr);
    html("td", n.toLocaleString(), tr, "num");
    html("span", null, html("td", null, tr, "barcell"), "bar").style.width = `${Math.max(1, Math.round((n / max) * 100))}%`;
  });
}

function render() {
  drawFootprint();
  drawRiver();
  drawSurvival();
  drawGaps();
  const n = state.data.notes;
  document.getElementById("notes").textContent =
    `From ${n.shows_with_setlist} shows with a setlist and ${n.songs} songs; a song played twice in one show counts once. ` +
    `The effective number of songs is exp of the entropy of the year's song shares: if every song had been played equally often, it would equal the songs played. ` +
    `A year with more shows plays more different songs for that reason alone, so the first chart counts the different songs expected in ${n.small_year} of the year's shows drawn at random (rarefaction); the table keeps the plain count beside it. ` +
    `"Changed" is 1 minus the overlap (Jaccard) of the year's songs with the previous year's. Years with fewer than ${n.small_year} shows are left out of the charts and greyed in the table. Counts are observed.`;
}

async function main() {
  try {
    const res = await fetch("data/turnover.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  for (const b of document.querySelectorAll("#river-by button")) b.onclick = () => {
    state.riverBy = b.dataset.v;
    const url = new URL(location.href);
    if (state.riverBy === "share") url.searchParams.set("river", "share"); else url.searchParams.delete("river");
    history.replaceState(null, "", url);
    drawRiver();
  };
  render();
  let pending = null;
  window.addEventListener("resize", () => { clearTimeout(pending); pending = setTimeout(render, 150); });
}

main();
