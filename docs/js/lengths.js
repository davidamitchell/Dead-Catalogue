// Song length: per song, the median and 10th to 90th percentile per year, or every timed
// performance as a beeswarm. Reads data/lengths.json, built by `python -m src.main site`.
"use strict";

const SVG_NS = "http://www.w3.org/2000/svg";
const state = { data: null, song: null, mode: "band", picked: null };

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

const mins = (s) => { const t = Math.round(s); return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, "0")}`; };
const showHref = (p) => `show.html#${p[0]}${p[3] > 1 ? `-${p[3]}` : ""}`;
const yearOf = (d) => +d.slice(0, 4) + (+d.slice(5, 7) - 1) / 12 + (+d.slice(8, 10) - 1) / 365;

function draw() {
  const svg = document.getElementById("plot");
  const song = state.song;
  const W = Math.max(320, Math.round(svg.parentElement.clientWidth)), H = 300;
  const M = { top: 12, right: 10, bottom: 26, left: 44 };
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  const pts = song.points;
  const y0 = pts[0][0].slice(0, 4), y1 = pts[pts.length - 1][0].slice(0, 4);
  document.getElementById("plot-sub").textContent = state.mode === "band"
    ? `Length of ${song.name} (minutes): median and 10th to 90th percentile by year, ${y0} to ${y1}`
    : `Length of each performance of ${song.name} (minutes), ${y0} to ${y1}`;
  const t0 = Math.min(+y0, +y1 - 4), t1 = +y1 + 1;
  // The axis tops out a little above the 99th percentile; longer times sit on the top edge as open rings.
  const sorted = pts.map((p) => p[1]).sort((a, b) => a - b);
  const top = Math.max(sorted[Math.floor(sorted.length * 0.99)] * 1.1, 60);
  const x = (t) => M.left + ((t - t0) / (t1 - t0)) * (W - M.left - M.right);
  const y = (s) => H - M.bottom - (Math.min(s, top) / top) * (H - M.top - M.bottom);
  const axis = el("g", { class: "axis" }, svg), grid = el("g", { class: "grid" }, svg);
  const step = top > 1800 ? 600 : top > 900 ? 300 : top > 360 ? 120 : 60;
  for (let s = 0; s <= top; s += step) {
    el("line", { x1: M.left, x2: W - M.right, y1: y(s), y2: y(s) }, grid);
    el("text", { x: M.left - 6, y: y(s) + 4, "text-anchor": "end" }, axis).textContent = `${s / 60}m`;
  }
  const span = t1 - t0, every = span > 20 ? 5 : span > 8 ? 2 : 1;
  for (let yr = Math.ceil(t0 / every) * every; yr < t1; yr += every) el("text", { x: x(yr), y: H - 8, "text-anchor": "middle" }, axis).textContent = yr;

  const hits = [];
  if (state.mode === "band") {
    const ys = song.years;
    if (ys.length) {
      // Consecutive years form one run; a year without enough times breaks the line and band.
      const runs = [];
      for (const r of ys) { const last = runs[runs.length - 1]; if (last && r[0] === last[last.length - 1][0] + 1) last.push(r); else runs.push([r]); }
      for (const run of runs) {
        const band = run.map((r) => `${x(r[0] + 0.5).toFixed(1)},${y(r[4]).toFixed(1)}`).concat([...run].reverse().map((r) => `${x(r[0] + 0.5).toFixed(1)},${y(r[2]).toFixed(1)}`));
        if (run.length > 1) el("polygon", { points: band.join(" "), fill: "var(--series-1)", "fill-opacity": 0.2 }, svg);
        else el("line", { x1: x(run[0][0] + 0.5), x2: x(run[0][0] + 0.5), y1: y(run[0][2]), y2: y(run[0][4]), stroke: "var(--series-1)", "stroke-opacity": 0.4, "stroke-width": 6 }, svg);
        el("path", { d: run.map((r, i) => `${i ? "L" : "M"}${x(r[0] + 0.5).toFixed(1)},${y(r[3]).toFixed(1)}`).join(""), fill: "none", stroke: "var(--series-1)", "stroke-width": 2 }, svg);
      }
      for (const r of ys) {
        el("circle", { cx: x(r[0] + 0.5), cy: y(r[3]), r: 4, fill: "var(--series-1)", stroke: "var(--surface-1)", "stroke-width": 2 }, svg);
        hits.push({ px: x(r[0] + 0.5), py: y(r[3]), text: `${r[0]}: median ${mins(r[3])} over ${r[1]} timed performances; 10th to 90th percentile ${mins(r[2])} to ${mins(r[4])}.` });
      }
    } else {
      el("text", { x: W / 2, y: H / 2, "text-anchor": "middle", class: "axis" }, svg).textContent = `No year has ${state.data.notes.min_year} timed performances`;
    }
  } else {
    // Beeswarm: each performance at its date, nudged up or down until it clears the others.
    const placed = [];
    for (const p of pts) {
      const px = x(yearOf(p[0]));
      const py = y(p[1]);
      let nx = px, k = 0;
      // Nudge sideways along the dates, never up or down, so the height stays the time.
      while (placed.some((q) => (q.px - nx) ** 2 + (q.py - py) ** 2 < 25) && k < 12) { k++; nx = px + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 2; }
      placed.push({ px: nx, py, p });
    }
    for (const q of placed) {
      const on = state.picked === q.p;
      const over = q.p[1] > top, colour = q.p[2] ? "var(--series-2)" : "var(--series-1)";
      el("circle", over ? { cx: q.px, cy: q.py, r: on ? 5 : 3, fill: "none", stroke: colour, "stroke-width": 1.5 } : { cx: q.px, cy: q.py, r: on ? 5 : 2.5, fill: colour, "fill-opacity": on ? 1 : 0.7 }, svg);
      hits.push({ px: q.px, py: q.py, p: q.p, fill: over ? "none" : colour, text: `${q.p[0]}: ${mins(q.p[1])}${q.p[2] ? ", segued into the next song" : ""}.` });
    }
  }
  // Touch-drag-lift (interface-design Rule 3): the finger moves the selection, the readout
  // below the chart shows it, and lifting commits it. A mouse click works the same way.
  const nearest = (evt) => {
    const box = svg.getBoundingClientRect();
    const sx = ((evt.clientX - box.left) / box.width) * W, sy = ((evt.clientY - box.top) / box.height) * H;
    let best = null, bd = Infinity;
    for (const h of hits) { const d = (h.px - sx) ** 2 + (h.py - sy) ** 2; if (d < bd) { bd = d; best = h; } }
    return best && bd <= (40 * (W / box.width)) ** 2 ? best : null;
  };
  const show = (h) => {
    const box2 = document.getElementById("picked");
    box2.replaceChildren(h.text);
    if (h.p) { box2.append(" "); const a = html("a", "Open the show", box2); a.href = showHref(h.p); }
    markSelected(svg, { cx: h.px, cy: h.py, r: 5, fill: h.fill || "var(--series-1)" }, h.p ? h.p[0] : h.text.split(":")[0], W, H);
  };
  const kept = hits.find((h) => h.p && h.p === state.picked);
  if (kept) markSelected(svg, { cx: kept.px, cy: kept.py, r: 5, fill: kept.fill }, kept.p[0], W, H);
  let dragging = false;
  svg.onpointerdown = (evt) => { dragging = true; svg.setPointerCapture(evt.pointerId); const h = nearest(evt); if (h) show(h); };
  svg.onpointermove = (evt) => { if (!dragging) return; const h = nearest(evt); if (h) show(h); };
  svg.onpointerup = (evt) => {
    dragging = false;
    const h = nearest(evt);
    if (!h) return;
    state.picked = h.p || null;
    show(h);
  };
  svg.setAttribute("aria-label", `${song.name}: length per year, ${pts.length} timed performances`);
  const key = document.getElementById("picked");
  if (!state.picked) {
    key.textContent = state.mode === "band"
      ? `${song.name}: ${pts.length} timed performances. The line is each year's median, the band the 10th to 90th percentile; touch and drag along the line to read each year.`
      : `${song.name}: ${pts.length} timed performances. Orange ones segued into the next song, so their track may include the transition; open rings ran longer than the axis. Touch and drag across the chart to read each one; lift to keep it.`;
  }
}

function drawExtremes() {
  const body = document.getElementById("extremes");
  body.replaceChildren();
  const pts = [...state.song.points].sort((a, b) => b[1] - a[1]);
  const rows = pts.length > 10 ? [...pts.slice(0, 5), ...pts.slice(-5)] : pts;
  rows.forEach((p, i) => {
    const tr = html("tr", null, body);
    const a = html("a", p[0], html("td", null, tr, "nowrap"));
    a.href = showHref(p);
    html("td", mins(p[1]), tr, "num");
    html("td", `${i < 5 && pts.length > 10 ? "longest" : pts.length > 10 ? "shortest" : ""}${p[2] ? " (segued)" : ""}`, tr, "muted");
  });
}

function drawCoverage() {
  const box = document.getElementById("coverage");
  box.replaceChildren();
  const cov = state.data.coverage;
  for (const [yr, n, t] of cov) {
    const s = html("span", null, box);
    s.style.height = `${n ? (t / n) * 100 : 0}%`;
    s.title = `${yr}: ${t} of ${n} song performances timed`;
  }
  document.getElementById("cov-first").textContent = cov[0][0];
  document.getElementById("cov-last").textContent = cov[cov.length - 1][0];
  document.getElementById("cov-sub").textContent = `Share of each year's song performances that have a time (%), ${cov[0][0]} to ${cov[cov.length - 1][0]}`;
}

function pick(name) {
  const song = state.data.songs.find((s) => s.name.toLowerCase() === name.trim().toLowerCase());
  if (!song) return;
  state.song = song;
  state.picked = null;
  history.replaceState(null, "", `#${encodeURIComponent(song.name)}`);
  draw();
  drawExtremes();
}

async function main() {
  try {
    const res = await fetch("data/lengths.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  if (!state.data.songs.length) {
    document.getElementById("notes").textContent = "No song has enough timed performances yet.";
    return;
  }
  const list = document.getElementById("song-list");
  for (const s of [...state.data.songs].sort((a, b) => a.name.localeCompare(b.name))) html("option", null, list).value = s.name;
  const input = document.getElementById("pick");
  input.onchange = () => pick(input.value);
  for (const b of document.querySelectorAll("[data-mode]")) {
    b.onclick = () => {
      state.mode = b.dataset.mode;
      state.picked = null;
      for (const c of document.querySelectorAll("[data-mode]")) c.setAttribute("aria-pressed", String(c === b));
      draw();
    };
  }
  let wanted = "";
  try { wanted = decodeURIComponent(location.hash.slice(1)); } catch { wanted = ""; }
  state.song = state.data.songs.find((s) => s.name === wanted) || state.data.songs[0];
  input.value = state.song.name;
  draw();
  drawExtremes();
  drawCoverage();
  window.addEventListener("resize", () => draw());
  const n = state.data.notes;
  document.getElementById("notes").textContent =
    `${n.timed} of ${n.plays} song performances (${Math.round((n.timed / n.plays) * 100)}%) have a time. ` +
    `A time is the length of the track that a recording's file names give for the song, so it includes any applause or tuning the taper left at its edges, and for a song that segued it may include the transition. ` +
    `A track that holds two songs times neither. Songs with fewer than ${n.min_song} timed performances are not listed; a year needs ${n.min_year} for its median and spread. ` +
    `A performance counts as segued when the chosen setlist or the track title marks it; one setlist source (deadlyarchive) records no segues, so where neither marks it, a segued performance is not flagged.`;
}

main();
