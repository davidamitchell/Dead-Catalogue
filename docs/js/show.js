// One show as a vertical arc diagram: songs top to bottom by set, a short arc for each
// segue into the next song, a long arc from a song to its return later in the show.
// Reads data/shows.json, built by `python -m src.main site`.
"use strict";

const marked = new URLSearchParams(location.search).get("song");

const SVG_NS = "http://www.w3.org/2000/svg";
// Each song is a link, so on a touch screen its row is a full target (interface-design Rule 1).
const ROW = matchMedia("(pointer: coarse)").matches ? 60 : 28;
const state = { data: null, at: 0, ages: null };

// Debut years (W-0119): each song's first year in the data, each show's mean over its songs
// (segments left out, each song once), and every show's mean sorted for the percentile.
function debuts(data) {
  const first = new Map();
  const means = data.shows.map(([date, , , , , sets]) => {
    // A row whose name matched no song ("(unmatched)") has no debut and is left out.
    const songs = new Set(sets.flatMap(([, rows]) => rows).filter((r) => !r[2] && !data.songs[r[0]].endsWith("(unmatched)")).map((r) => r[0]));
    for (const s of songs) if (!first.has(s)) first.set(s, +date.slice(0, 4));
    return songs;
  }).map((songs) => songs.size ? [...songs].reduce((a, s) => a + first.get(s), 0) / songs.size : null);
  return { means, sorted: means.filter((m) => m !== null).sort((a, b) => a - b) };
}

function percentile(sorted, x) {
  let lo = 0, hi = sorted.length;
  while (lo < hi) { const mid = (lo + hi) >> 1; if (sorted[mid] < x) lo = mid + 1; else hi = mid; }
  return Math.floor(100 * lo / sorted.length);
}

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

function draw() {
  const [date, n, venue, place, released, sets] = state.data.shows[state.at];
  const names = state.data.songs;
  document.getElementById("title").replaceChildren(showWhen(date, n), ` · ${venue}`);
  const songs = sets.flatMap(([, rows]) => rows).filter((r) => !r[2]).length;
  document.getElementById("sub").replaceChildren(
    ...placeNodes(place), `${place ? " · " : ""}${songs} songs${released ? " · officially released (all or part)" : ""}`);
  const stats = document.getElementById("stats");
  stats.replaceChildren();
  const mean = state.ages.means[state.at];
  if (mean !== null) {
    html("dt", null, stats).append(link("glossary.html#debut-year", "Average debut year of its songs"));
    html("dd", `${mean.toFixed(1)}, newer than ${percentile(state.ages.sorted, mean)}% of shows`, stats);
  }
  document.getElementById("arcs-sub").textContent = `Songs of ${date} in the order played; arcs join segues and returns`;
  document.getElementById("pick").value = date;
  const step = (s) => s && [`#${showId(s[0], s[1])}`, showWhen(s[0], s[1])];
  drawSteps(document.getElementById("steps"), "show", step(state.data.shows[state.at - 1]), step(state.data.shows[state.at + 1]));
  history.replaceState(null, "", `#${showId(date, n)}`);
  document.getElementById("home").href = `shows/${showId(date, n)}.html`;

  const svg = document.getElementById("arcs");
  const W = Math.max(320, Math.round(svg.parentElement.clientWidth));
  const gutter = Math.min(140, W * 0.3);
  const rows = [];
  let yPos = 8;
  for (const [label, items] of sets) {
    rows.push({ label, y: yPos + 12 });
    yPos += 28;
    items.forEach(([song, segue, segment], i) => {
      rows.push({ song, segue: segue && i < items.length - 1, segment, y: yPos + ROW / 2 });
      yPos += ROW;
    });
    yPos += 6;
  }
  const H = yPos + 8;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  const x0 = gutter;
  const plays = rows.filter((r) => r.song !== undefined);
  // Returns: a song seen earlier in the show, not straight after itself.
  const seen = new Map();
  plays.forEach((r, i) => {
    if (r.segment) return;
    if (seen.has(r.song) && seen.get(r.song) < i - 1) {
      const from = plays[seen.get(r.song)];
      const span = r.y - from.y;
      el("path", { d: `M${x0},${from.y} C${x0 - Math.min(gutter - 8, span / 2)},${from.y} ${x0 - Math.min(gutter - 8, span / 2)},${r.y} ${x0},${r.y}`, fill: "none", stroke: "var(--series-2)", "stroke-width": 2 }, svg);
    }
    seen.set(r.song, i);
  });
  plays.forEach((r, i) => {
    if (r.segue && plays[i + 1]) {
      const to = plays[i + 1];
      el("path", { d: `M${x0},${r.y} C${x0 - 14},${r.y} ${x0 - 14},${to.y} ${x0},${to.y}`, fill: "none", stroke: "var(--series-1)", "stroke-width": 2 }, svg);
    }
  });
  for (const r of rows) {
    if (r.song === undefined) {
      el("text", { x: x0 + 12, y: r.y, "font-weight": 600, fill: "var(--text-primary)" }, svg).textContent = r.label || "Set";
      continue;
    }
    el("circle", { cx: x0, cy: r.y, r: 4, fill: r.segment ? "var(--text-secondary)" : "var(--series-1)", stroke: "var(--surface-1)", "stroke-width": 2 }, svg);
    const address = !r.segment && ADDRESSES.songs[names[r.song]];
    const at = address ? el("a", { href: `${SITE}songs/${address}.html` }, svg) : svg;
    if (address) el("rect", { x: x0 + 10, y: r.y - ROW / 2, width: W - x0 - 10, height: ROW, fill: "transparent" }, at);
    const t = el("text", { x: x0 + 12, y: r.y + 4, fill: address ? "var(--link)" : "var(--text-secondary)" }, at);
    t.textContent = names[r.song] + (r.segue ? " >" : "");
    // A song named in the address (?song=, from a song page) is marked: a ring and bold text.
    if (marked && names[r.song] === marked) {
      t.setAttribute("font-weight", 700);
      el("circle", { cx: x0, cy: r.y, r: 9, fill: "none", stroke: "var(--surface-1)", "stroke-width": 5 }, svg);
      el("circle", { cx: x0, cy: r.y, r: 9, fill: "none", stroke: "var(--text-primary)", "stroke-width": 2.5 }, svg);
    }
  }
  svg.setAttribute("aria-label", `Setlist of ${date} with segue and return arcs`);
  onThisDate(date);
}

// On this date (W-0117): the shows on the same day and month in other years, each a link.
function onThisDate(date) {
  const list = document.getElementById("otd");
  list.replaceChildren();
  const same = state.data.shows.filter(([d, k]) => d.slice(5) === date.slice(5) && d.slice(0, 4) !== date.slice(0, 4));
  document.getElementById("otd-head").hidden = same.length === 0;
  for (const [d, k, venue] of same) {
    const a = html("a", null, html("li", null, list));
    a.href = `#${showId(d, k)}`;
    a.append(showWhen(d, k));
    html("span", venue, a, "count");
  }
}

function goTo(date, n) {
  const i = state.data.shows.findIndex((s) => s[0] >= date && (!n || s[0] > date || s[1] >= n));
  state.at = i < 0 ? state.data.shows.length - 1 : i;
  draw();
}

async function main() {
  try {
    const res = await fetch("data/shows.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
    state.ages = debuts(state.data);
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  const key = document.getElementById("key");
  for (const [label, colour] of [["segue into the next song", "--series-1"], ["the song comes back later", "--series-2"], ["Drums, Space and other segments", "--text-secondary"]]) {
    const item = html("span", null, key);
    html("i", null, item).style.background = `var(${colour})`;
    item.append(label);
  }
  document.getElementById("pick").onchange = (e) => { if (e.target.value) goTo(e.target.value); };
  document.getElementById("random").onclick = () => { state.at = Math.floor(Math.random() * state.data.shows.length); draw(); };
  const fromHash = () => {
    const [date, n] = location.hash.slice(1).split(/-(?=\d$)/);
    goTo(/^\d{4}-\d{2}-\d{2}$/.test(date || "") ? date : "1977-05-08", n ? +n : undefined);
  };
  fromHash();
  // A link to another show on this page (previous, next, On this date) moves the address; Back returns to the last show.
  window.addEventListener("hashchange", () => { fromHash(); window.scrollTo(0, 0); });
  window.addEventListener("resize", () => draw());
  document.getElementById("notes").textContent =
    `${state.data.notes.shows_with_setlist} shows have a setlist; this is the setlist the catalogue chose for each show among its sources. ` +
    `Previous and next step through shows with a setlist. Segue marks come from the chosen source; some sources do not record segues.`;
}

main();
