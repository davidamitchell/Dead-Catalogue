// Oddities view: every show's surprise score over time, and a ranked list of the same data.
// Reads data/surprise.json, built by `python -m src.main site`. Flag values match src/site.py.
"use strict";

const UNHEARD = 1;
const DEBUT = 2;
const SVG_NS = "http://www.w3.org/2000/svg";
const M = { top: 20, right: 12, bottom: 32, left: 36 };
let W = 960, H = 420;

const state = { data: null, maxBits: 1, measure: "era", form: "ranked", hideFragments: true, selected: null };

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

function dayNumber(date) {
  return Date.UTC(+date.slice(0, 4), +date.slice(5, 7) - 1, +date.slice(8, 10)) / 864e5;
}

function label(show) {
  return show.n > 1 ? `${show.date} (show ${show.n})` : show.date;
}

function visibleShows() {
  const min = state.data.notes.full_setlist_min_songs;
  return state.data.shows.filter(
    (s) => value(s) !== null && (!state.hideFragments || s.songs.length >= min)
  );
}

function unheardNames(show) {
  return show.songs.filter((x) => x[2] & UNHEARD).map((x) => state.data.songs[x[0]]);
}

function signed(v) {
  return (v > 0 ? "+" : "") + v.toFixed(2);
}

// The measure plotted and ranked: the show's percentile among shows near it in time
// ("era"), or its raw bits above expected ("bits").
function value(s) {
  return state.measure === "era" ? s.era : s.excess;
}

function shown(s) {
  return state.measure === "era" ? `odder than ${Math.round(s.era)}% of nearby shows` : `${signed(s.excess)} bits`;
}

function drawTimeline() {
  const svg = document.getElementById("plot");
  // Draw at the container's own width so text stays 12px on a phone.
  W = Math.max(320, Math.round(svg.parentElement.clientWidth));
  H = W < 600 ? 340 : 420;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  const shows = visibleShows();
  const all = state.data.shows.filter((s) => value(s) !== null);
  const era = state.measure === "era";
  const x0 = dayNumber(all[0].date.slice(0, 4) + "-01-01");
  const x1 = dayNumber(String(+all[all.length - 1].date.slice(0, 4) + 1) + "-01-01");
  const yMax = era ? 100 : Math.ceil(Math.max(...all.map((s) => s.excess)));
  const yMin = era ? 0 : Math.floor(Math.min(...all.map((s) => s.excess)));
  const tick = era ? 25 : 1;
  const x = (d) => M.left + ((dayNumber(d) - x0) / (x1 - x0)) * (W - M.left - M.right);
  const y = (v) => H - M.bottom - ((v - yMin) / (yMax - yMin)) * (H - M.top - M.bottom);

  const grid = el("g", { class: "grid" }, svg);
  const axis = el("g", { class: "axis" }, svg);
  for (let v = yMin; v <= yMax; v += tick) {
    el("line", { x1: M.left, x2: W - M.right, y1: y(v), y2: y(v) }, grid);
    const t = el("text", { x: M.left - 8, y: y(v) + 4, "text-anchor": "end" }, axis);
    t.textContent = era ? v : v > 0 ? `+${v}` : v;
  }
  document.getElementById("plot-sub").textContent = `${era ? `Odder than this share of shows within ${state.data.notes.prior_months} months either side (%)` : `Surprise above the ${state.data.notes.prior_months} months before (bits per song)`}, by show date, ${all[0].date.slice(0, 4)} to ${all[all.length - 1].date.slice(0, 4)}`;
  const yTitle = el("text", { x: M.left + 4, y: 12 }, axis);
  yTitle.textContent = era
    ? `Odder than this % of shows within ${state.data.notes.prior_months} months either side`
    : "Surprise above the months before, bits per song";
  const firstYear = +all[0].date.slice(0, 4);
  const lastYear = +all[all.length - 1].date.slice(0, 4);
  const step = W < 600 ? 10 : 5;
  for (let year = Math.ceil(firstYear / step) * step; year <= lastYear; year += step) {
    const t = el("text", { x: x(`${year}-01-01`), y: H - 10, "text-anchor": "middle" }, axis);
    t.textContent = year;
    el("line", { x1: x(`${year}-01-01`), x2: x(`${year}-01-01`), y1: H - M.bottom, y2: H - M.bottom + 4 }, axis);
  }
  el("line", { x1: M.left, x2: W - M.right, y1: H - M.bottom, y2: H - M.bottom }, axis);

  // Reference: zero bits is a show as predictable as the months before it; 50% is a
  // show in the middle of its own time.
  const ref = era ? 50 : 0;
  el("line", { x1: M.left, x2: W - M.right, y1: y(ref), y2: y(ref), stroke: "var(--text-secondary)", "stroke-width": 1, "stroke-dasharray": "4 3" }, svg);

  const dots = el("g", {}, svg);
  const points = shows.map((s) => {
    const px = x(s.date), py = y(value(s));
    const selected = state.selected === s;
    el("circle", {
      cx: px, cy: py, r: selected ? 6 : 4,
      fill: selected ? "var(--series-2)" : "var(--series-1)",
      stroke: "var(--surface-1)", "stroke-width": 2,
    }, dots);
    return { s, px, py };
  });
  const sel = points.find((p) => p.s === state.selected);
  if (sel) markSelected(svg, { cx: sel.px, cy: sel.py, r: 6, fill: "var(--series-2)" }, label(sel.s), W, H);

  const tip = document.getElementById("tip");
  const nearest = (evt) => {
    const box = svg.getBoundingClientRect();
    const sx = ((evt.clientX - box.left) / box.width) * W;
    const sy = ((evt.clientY - box.top) / box.height) * H;
    let best = null, bestD = Infinity;
    for (const p of points) {
      const d = (p.px - sx) ** 2 + (p.py - sy) ** 2;
      if (d < bestD) { bestD = d; best = p; }
    }
    // Hit radius about 24px on screen.
    const scale = W / box.width;
    return bestD <= (24 * scale) ** 2 ? best : null;
  };
  svg.onpointermove = (evt) => {
    const p = nearest(evt);
    if (!p) { tip.style.display = "none"; return; }
    tip.replaceChildren();
    html("strong", shown(p.s), tip);
    html("div", `${label(p.s)} · ${p.s.venue}`, tip);
    const odd = unheardNames(p.s);
    html("div", odd.length ? `Not in the months before: ${odd.slice(0, 4).join(", ")}${odd.length > 4 ? "…" : ""}`   : "Every song was played in the months before", tip, "muted");
    const box = svg.getBoundingClientRect();
    const left = (p.px / W) * box.width;
    tip.style.left = `${Math.min(left + 12, box.width - 290)}px`;
    tip.style.top = `${(p.py / H) * box.height + 12}px`;
    tip.style.display = "block";
  };
  svg.onpointerleave = () => { tip.style.display = "none"; };
  svg.onclick = (evt) => {
    const p = nearest(evt);
    if (p) select(p.s);
  };
}

function drawRanked() {
  const body = document.getElementById("ranked-rows");
  body.replaceChildren();
  const top = [...visibleShows()].sort((a, b) => value(b) - value(a) || b.excess - a.excess || a.date.localeCompare(b.date) || a.n - b.n).slice(0, 100);
  for (const s of top) {
    const tr = html("tr", null, body, state.selected === s ? "picked" : undefined);
    const a = hereLink(`#${showId(s.date, s.n)}`, showWhen(s.date, s.n), () => select(s));
    if (state.selected === s) a.setAttribute("aria-current", "true");
    html("td", null, tr).append(a);
    html("td", null, tr, "names").append(s.venue && s.place ? `${s.venue}, ` : s.venue, ...placeNodes(s.place));
    html("td", s.songs.length, tr, "num");
    html("td", state.measure === "era" ? `${Math.round(s.era)}%` : signed(s.excess), tr, "num");
    html("td", null, tr, "names").append(...spaced(unheardNames(s).map(songLink), ", "));
  }
}

function drawDetail() {
  const box = document.getElementById("detail");
  box.replaceChildren();
  const s = state.selected;
  if (!s) return;
  html("h2", null, box).append(showLink(s.date, s.n), ` · ${s.venue}${s.place ? ", " : ""}`, ...placeNodes(s.place));
  if (state.form === "ranked") {
    // The list and the timeline are two forms of one view: one tap shows this show on the timeline.
    const go = html("button", "Show on the timeline", box);
    go.type = "button";
    go.onclick = () => {
      state.form = "timeline";
      render();
      document.getElementById("timeline").scrollIntoView({ behavior: "smooth", block: "start" });
    };
  }
  if (s.era !== null) html("p", `Odder than ${Math.round(s.era)}% of the full shows within ${state.data.notes.prior_months} months either side of it.`, box);
  html("p", `${signed(s.excess)} bits per song above what the ${state.data.notes.prior_months} months before would predict (this show ${s.score.toFixed(2)}, expected ${s.baseline.toFixed(2)}, over ${s.songs.length} songs). Bars show each song's surprise; longer means the band had rarely or never played it in those months.`, box, "muted");
  const table = html("table", null, html("div", null, box, "scroll"));
  const head = html("tr", null, html("thead", null, table));
  html("th", "Song", head);
  html("th", "Surprise", head, "num");
  html("th", "", head).style.width = "35%";
  const body = html("tbody", null, table);
  const max = state.maxBits;
  for (const [i, bits, flags] of s.songs) {
    const tr = html("tr", null, body);
    const name = html("td", null, tr);
    name.append(songLink(state.data.songs[i]));
    if (flags & DEBUT) html("span", "debut", name, "tag");
    else if (flags & UNHEARD) html("span", `not in the ${state.data.notes.prior_months} months before`, name, "tag");
    html("td", bits.toFixed(1), tr, "num");
    const cell = html("td", null, tr);
    const bar = html("span", null, cell, "bar");
    bar.style.width = `${Math.round((bits / max) * 100)}%`;
  }
}

function drawNotes() {
  const n = state.data.notes;
  const shown = visibleShows().length;
  document.getElementById("notes").textContent =
    `${n.shows_with_setlist} shows have a setlist; ${n.scored} have at least ${n.min_prior_shows} shows in the ${n.prior_months} months before, enough to score; ` +
    `${shown} are shown. Fragments are setlists under ${n.full_setlist_min_songs} songs. ` +
    `${n.segments.join(", ")} are segments, not songs, and are left out; and ${n.unmatched_rows} setlist rows with an unmatched song name are not scored. ` +
    `What this shows is observed, not tested: a high score can come from a special event, a guest, or a gap in the data before it.`;
  document.getElementById("fragments-label").textContent = `Hide fragments (under ${n.full_setlist_min_songs} songs)`;
}

function select(show) {
  state.selected = show;
  history.replaceState(null, "", `#${showId(show.date, show.n)}`);
  render();
  document.getElementById("detail").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function render() {
  document.getElementById("timeline").hidden = state.form !== "timeline";
  document.getElementById("ranked").hidden = state.form !== "ranked";
  for (const b of document.querySelectorAll("[data-measure]")) b.setAttribute("aria-pressed", String(b.dataset.measure === state.measure));
  document.getElementById("rank-head").replaceChildren(state.measure === "era"
    ? measureLink("for-its-time", "Odder than nearby shows")
    : measureLink("bits-above-expected", "Surprise above expected"));
  for (const b of document.querySelectorAll("[data-form]")) b.setAttribute("aria-pressed", String(b.dataset.form === state.form));
  if (state.form === "timeline") drawTimeline(); else drawRanked();
  drawDetail();
  drawNotes();
}

async function main() {
  try {
    const res = await fetch("data/surprise.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  state.maxBits = state.data.shows.reduce((m, x) => x.songs.reduce((k, y) => Math.max(k, y[1]), m), 1);
  document.getElementById("lede").textContent = document.getElementById("lede").textContent.replace("the months before it", `the ${state.data.notes.prior_months} months before it`);
  for (const b of document.querySelectorAll("[data-measure]")) b.onclick = () => {
    // A percentile is flat over time by construction, so its natural form is the list.
    state.measure = b.dataset.measure;
    state.form = state.measure === "era" ? "ranked" : "timeline";
    render();
  };
  for (const b of document.querySelectorAll("[data-form]")) b.onclick = () => { state.form = b.dataset.form; render(); };
  document.getElementById("hide-fragments").onchange = (e) => { state.hideFragments = e.target.checked; render(); };
  const asked = state.data.shows.find((s) => s.excess !== null && showId(s.date, s.n) === location.hash.slice(1));
  if (asked) select(asked); else render();
  let pending = null;
  window.addEventListener("resize", () => { clearTimeout(pending); pending = setTimeout(render, 150); });
}

main();
