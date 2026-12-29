// Across the years: weekly calendar, bump chart of top songs, show length, releases.
// Reads data/years.json and data/repertoire.json, built by `python -m src.main site`.
"use strict";

const SVG_NS = "http://www.w3.org/2000/svg";
const SONGS = 12;
const state = { years: null, rep: null, cal: "all", song: null };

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

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function rgb(hex) {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

function mix(a, b, t) {
  return `rgb(${a.map((x, i) => Math.round(x + (b[i] - x) * t)).join(",")})`;
}

function week(date) {
  const d = Date.UTC(+date.slice(0, 4), +date.slice(5, 7) - 1, +date.slice(8, 10));
  return Math.min(52, Math.floor((d - Date.UTC(+date.slice(0, 4), 0, 1)) / (7 * 864e5)));
}

function allShows() {
  return Object.values(state.years.years).flatMap((y) => y.shows);
}

// Shows as text: each date a link, then its venue.
const named = (shows, after = () => "") =>
  shows.flatMap((s, i) => [showLink(s[0], s[1]), ` ${s[2]}${after(s)}${i < shows.length - 1 ? "; " : ""}`]);

function drawWeeks() {
  const canvas = document.getElementById("weeks");
  const years = Object.keys(state.years.years);
  const width = Math.round(canvas.parentElement.clientWidth);
  const left = 34;
  const cell = Math.max(4, Math.floor((width - left) / 53));
  const W = left + cell * 53, H = cell * years.length;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = W * ratio; canvas.height = H * ratio;
  canvas.style.width = `${W}px`; canvas.style.height = `${H}px`;
  const ctx = canvas.getContext("2d");
  ctx.scale(ratio, ratio);
  const counts = new Map();
  for (const s of allShows()) {
    if (state.cal === "released" && !s[5]) continue;
    const key = `${s[0].slice(0, 4)},${week(s[0])}`;
    if (!counts.has(key)) counts.set(key, []);
    counts.get(key).push(s);
  }
  const lo = rgb(cssVar("--grid")), hi = rgb(cssVar(state.cal === "released" ? "--series-2" : "--series-1"));
  ctx.font = "10px system-ui, sans-serif";
  ctx.textBaseline = "middle";
  years.forEach((y, r) => {
    if (+y % 5 === 0) { ctx.fillStyle = cssVar("--text-secondary"); ctx.fillText(y, 0, r * cell + cell / 2); }
    for (let w = 0; w < 53; w++) {
      const n = (counts.get(`${y},${w}`) || []).length;
      ctx.fillStyle = n ? mix(lo, hi, 0.35 + 0.65 * Math.min(1, n / 5)) : cssVar("--grid");
      ctx.fillRect(left + w * cell, r * cell, cell - 1, cell - 1);
    }
  });
  canvas.onclick = (evt) => {
    const box = canvas.getBoundingClientRect();
    const w = Math.floor((evt.clientX - box.left - left) / cell), r = Math.floor((evt.clientY - box.top) / cell);
    if (w < 0 || w >= 53 || r < 0 || r >= years.length) return;
    const shows = counts.get(`${years[r]},${w}`) || [];
    document.getElementById("week-note").replaceChildren(...(shows.length
      ? named(shows, (s) => (s[5] ? " (released)" : ""))
      : [`No ${state.cal === "released" ? "released " : ""}shows in week ${w + 1} of `, yearLink(years[r]), "."]));
  };
  document.getElementById("weeks-sub").textContent = `${state.cal === "released" ? "Officially released shows" : "Shows"} per week (count), ${years[0]} to ${years[years.length - 1]}`;
  for (const b of document.querySelectorAll("[data-cal]")) b.setAttribute("aria-pressed", String(b.dataset.cal === state.cal));
}

// The SONGS most played songs as small multiples: each a line of the share of that year's
// shows that played it, all on the same 0 to 100% scale so they compare directly. A bump
// chart of yearly ranks was tried first; ranks churn so much from year to year (many songs
// tie on a few plays) that its lines crossed into a tangle.
function drawBump() {
  const box = document.getElementById("bump-box");
  box.replaceChildren();
  const { years, songs, shows_per_year: perYear } = state.rep;
  const total = (s) => s.per_year.reduce((a, b) => a + b, 0);
  const top = [...songs].sort((a, b) => total(b) - total(a)).slice(0, SONGS);
  for (const s of top) {
    const cell = html("div", null, box, "multiple");
    html("div", null, cell, "multiple-name").append(songLink(s.name));
    const W = 200, H = 60;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img" }, cell);
    const x = (i) => 2 + (i / (years.length - 1)) * (W - 4);
    const y = (v) => H - 2 - v * (H - 4);
    el("line", { x1: 0, x2: W, y1: y(0), y2: y(0), stroke: "var(--rule)" }, svg);
    el("line", { x1: 0, x2: W, y1: y(0.5), y2: y(0.5), stroke: "var(--grid)" }, svg);
    const share = s.per_year.map((n, i) => (perYear[i] ? n / perYear[i] : 0));
    // A year with too few shows breaks the line and shows as a hollow dot.
    const thin = (i) => perYear[i] < state.rep.notes.small_year;
    let d = "", pen = false;
    share.forEach((v, i) => {
      if (thin(i)) { pen = false; return; }
      d += `${pen ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`;
      pen = true;
    });
    el("path", { d, fill: "none", stroke: "var(--series-1)", "stroke-width": 2 }, svg);
    share.forEach((v, i) => { if (thin(i)) el("circle", { cx: x(i), cy: y(v), r: 2.5, fill: "none", stroke: "var(--series-1)", "stroke-width": 1 }, svg); });
    const peak = share.reduce((best, v, i) => (!thin(i) && v > share[best] ? i : best), share.findIndex((_, i) => !thin(i)));
    svg.setAttribute("aria-label", `${s.name}: played in ${Math.round(share[peak] * 100)}% of ${years[peak]}'s shows at its peak`);
    html("div", null, cell, "muted multiple-foot").append(`peak ${Math.round(share[peak] * 100)}% in `, yearLink(years[peak]), `; ${total(s)} shows`);
  }
  document.getElementById("bump-note").textContent =
    `The ${SONGS} most played songs. Each line is the share of that year's shows that played the song, ${years[0]} to ${years[years.length - 1]}; the faint line is 50%. Years with fewer than ${state.rep.notes.small_year} shows (1965 with 3, 1975 with 4) break the line and show as hollow dots, since a share of so few shows does not compare.`;
}

function drawLength() {
  const svg = document.getElementById("length");
  const years = Object.keys(state.years.years);
  const W = Math.max(320, Math.round(svg.parentElement.clientWidth)), H = 240;
  const M = { top: 10, right: 8, bottom: 24, left: 30 };
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  const all = years.map((y) => state.years.years[y].shows.map((s) => s[4]).sort((a, b) => a - b));
  const yMax = Math.max(...all.flat());
  const x = (i) => M.left + ((i + 0.5) / years.length) * (W - M.left - M.right);
  const y = (v) => H - M.bottom - (v / yMax) * (H - M.top - M.bottom);
  const q = (xs, p) => xs[Math.floor((xs.length - 1) * p)];
  const axis = el("g", { class: "axis" }, svg), grid = el("g", { class: "grid" }, svg);
  for (const v of [0, 10, 20, 30]) {
    if (v > yMax) continue;
    el("line", { x1: M.left, x2: W - M.right, y1: y(v), y2: y(v) }, grid);
    el("text", { x: M.left - 6, y: y(v) + 4, "text-anchor": "end" }, axis).textContent = v;
  }
  const bw = Math.max(3, (W - M.left - M.right) / years.length - 3);
  all.forEach((xs, i) => {
    if (!xs.length) return;
    const g = el("g", {}, svg);
    el("line", { x1: x(i), x2: x(i), y1: y(xs[0]), y2: y(xs[xs.length - 1]), stroke: "var(--text-secondary)" }, g);
    el("rect", { x: x(i) - bw / 2, y: y(q(xs, 0.75)), width: bw, height: Math.max(1, y(q(xs, 0.25)) - y(q(xs, 0.75))), fill: "var(--series-1)", rx: 2 }, g);
    el("line", { x1: x(i) - bw / 2, x2: x(i) + bw / 2, y1: y(q(xs, 0.5)), y2: y(q(xs, 0.5)), stroke: "var(--surface-1)", "stroke-width": 2 }, g);
    el("title", {}, g).textContent = `${years[i]}: median ${q(xs, 0.5)} songs, middle half ${q(xs, 0.25)} to ${q(xs, 0.75)}, range ${xs[0]} to ${xs[xs.length - 1]}`;
    if (+years[i] % 5 === 0) el("text", { x: x(i), y: H - 6, "text-anchor": "middle" }, axis).textContent = years[i];
  });
  const longest = allShows().reduce((a, b) => (b[4] > a[4] ? b : a));
  svg.setAttribute("aria-label", "Songs per show by year: median, middle half and range");
  document.getElementById("length-note").replaceChildren(...linkedText(
    `For each year, the bar spans the middle half of shows by number of songs, the white line is the median, and the thin line the shortest to the longest. The most songs in one show: ${longest[4]}, on ${longest[0]} at ${longest[2]}. Partial setlists pull the low end down.`,
    [["show", longest[0], longest[1]]]));
}

function drawReleases() {
  const body = document.getElementById("releases");
  body.replaceChildren();
  const years = Object.keys(state.years.years);
  let total = 0;
  for (const yr of years) {
    const shows = state.years.years[yr].shows;
    const released = shows.filter((s) => s[5]);
    total += released.length;
    const tr = html("tr", null, body);
    html("td", null, tr).append(yearLink(yr));
    const open = html("button", `${released.length} of ${shows.length}`, html("td", null, tr, "num"), "link");
    open.type = "button";
    open.setAttribute("aria-label", `${released.length} of ${shows.length} released: list the ${yr} shows`);
    const share = shows.length ? released.length / shows.length : 0;
    const bar = html("span", null, html("td", null, tr, "barcell"), "bar");
    bar.style.width = `${Math.max(1, Math.round(share * 100))}%`;
    bar.style.background = "var(--series-2)";
    open.onclick = () => {
      document.getElementById("release-list").replaceChildren(...(released.length
        ? [yearLink(yr), ": ", ...named(released)]
        : ["No ", yearLink(yr), " show is tagged as released."]));
      document.getElementById("release-list").scrollIntoView({ behavior: "smooth", block: "nearest" });
    };
  }
  document.getElementById("release-note").textContent =
    `${total} shows are tagged as officially released (from jerrybase's tags). Bars are each year's share. Tap a year's count for its released shows. Tags mark a release of all or part of a show.`;
}

function render() {
  drawWeeks();
  drawBump();
  drawLength();
  drawReleases();
  document.getElementById("notes").textContent =
    `From ${state.years.notes.shows_with_setlist} shows with a setlist; a song counts once per show. Weeks start on 1 January.`;
}

async function main() {
  try {
    const [a, b] = await Promise.all([fetch("data/years.json"), fetch("data/repertoire.json")]);
    if (!a.ok || !b.ok) throw new Error(`HTTP ${a.ok ? b.status : a.status}`);
    state.years = await a.json();
    state.rep = await b.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data files did not load (${err.message}). Build them with: python -m src.main site`;
    return;
  }
  for (const b of document.querySelectorAll("[data-cal]")) b.onclick = () => { state.cal = b.dataset.cal; drawWeeks(); };
  render();
  let pending = null;
  window.addEventListener("resize", () => { clearTimeout(pending); pending = setTimeout(render, 150); });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", render);
}

main();
