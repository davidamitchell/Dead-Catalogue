// Lineup: stints, exact changes, keyboard chair and one musician with and without.
// Reads data/lineup.json, built by `python -m src.main site`.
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

const day = (d) => Date.UTC(+d.slice(0, 4), +d.slice(5, 7) - 1, +d.slice(8, 10));

function drawStints() {
  const svg = document.getElementById("stints");
  const stints = state.data.stints;
  const people = [];
  for (const [m] of stints) if (!people.includes(m)) people.push(m);
  const W = Math.max(320, Math.round(svg.parentElement.clientWidth));
  const row = 26, M = { top: 8, right: 10, bottom: 24, left: Math.min(150, W * 0.38) };
  const H = M.top + people.length * row + M.bottom;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  const t0 = Date.UTC(1965, 0, 1), t1 = Date.UTC(1996, 0, 1);
  const x = (d) => M.left + ((day(d) - t0) / (t1 - t0)) * (W - M.left - M.right);
  const axis = el("g", { class: "axis" }, svg), grid = el("g", { class: "grid" }, svg);
  for (let yr = 1965; yr <= 1995; yr += 5) {
    const px = x(`${yr}-01-01`);
    el("line", { x1: px, x2: px, y1: M.top, y2: H - M.bottom }, grid);
    el("text", { x: px, y: H - 6, "text-anchor": "middle" }, axis).textContent = yr;
  }
  const bars = [];
  people.forEach((m, i) => {
    const cy = M.top + i * row + row / 2;
    const chosen = state.picked && state.picked[0] === m;
    const name = el("text", { x: M.left - 6, y: cy + 4, "text-anchor": "end" }, axis);
    name.textContent = m;
    if (chosen) { name.style.fill = "var(--text-primary)"; name.style.fontWeight = "700"; }
    for (const s of stints.filter((t) => t[0] === m)) {
      const x0 = x(s[1]), x1 = Math.max(x0 + 3, x(s[2]) + 2);
      const on = state.picked === s;
      el("rect", { x: x0, y: cy - 5, width: x1 - x0, height: 10, rx: 4, fill: on ? "var(--series-2)" : "var(--series-1)" }, svg);
      bars.push({ s, x0, x1, cy });
    }
  });
  const sel = bars.find((b) => b.s === state.picked);
  if (sel) markSelected(svg, { x: sel.x0, y: sel.cy - 5, width: sel.x1 - sel.x0, height: 10, fill: "var(--series-2)" }, null, W, H);
  svg.onclick = (evt) => {
    const box = svg.getBoundingClientRect();
    const sx = ((evt.clientX - box.left) / box.width) * W, sy = ((evt.clientY - box.top) / box.height) * H;
    const hit = bars.find((b) => Math.abs(b.cy - sy) <= row / 2 && sx >= b.x0 - 8 && sx <= b.x1 + 8);
    if (!hit) return;
    state.picked = hit.s;
    drawStints();
    const box2 = document.getElementById("picked");
    box2.replaceChildren();
    html("strong", null, box2).append(personLink(hit.s[0]));
    box2.append(`: ${hit.s[3]} shows, from `, showLink(hit.s[1]), " to ", showLink(hit.s[2]), ".");
  };
  svg.setAttribute("aria-label", `${people.length} musicians and their ${stints.length} stints, 1965 to 1995`);
}

function drawChanges() {
  const body = document.getElementById("changes");
  body.replaceChildren();
  for (const [date, joined, left] of state.data.changes) {
    const tr = html("tr", null, body);
    html("td", null, tr).append(showLink(date));
    html("td", null, tr, "names").append(...spaced(joined.map(personLink), ", "));
    html("td", null, tr, "names").append(...spaced(left.map(personLink), ", "));
  }
}

const per100 = (n, shows) => `${((n / shows) * 100).toFixed(1)} per 100 shows`;

function songList(title, songs, parent, shows) {
  const once = document.getElementById("once").checked;
  const shown = songs.filter(([, n]) => once || n > 1).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
  const p = html("p", null, parent, "names");
  html("strong", `${title}: ${shown.length}${once ? "" : ` played more than once (of ${songs.length})`}, ${per100(shown.length, shows)}`, p);
  p.append(": ");
  if (!shown.length) p.append("none");
  shown.forEach(([s, n], i) => p.append(songLink(s), ` ${n}${i < shown.length - 1 ? ", " : ""}`));
}

function drawKeyboards() {
  const box = document.getElementById("keyboards");
  box.replaceChildren();
  for (const k of state.data.keyboards) {
    const name = k.players.length ? k.players.join(" and ") : "No personnel facts";
    const det = html("details", null, box);
    const once = document.getElementById("once").checked;
    const count = (list) => list.filter(([, n]) => once || n > 1).length;
    html("summary", `${name}: ${per100(count(k.arrived), k.shows)} arrived, ${per100(count(k.left), k.shows)} left (${k.shows} shows)`, det);
    const meta = html("p", null, det, "muted");
    if (k.players.length) meta.append(...spaced(k.players.map(personLink), " and "), ": ");
    meta.append(`${k.shows} shows, `, showLink(k.first), " to ", showLink(k.last));
    songList("Arrived", k.arrived, det, k.shows);
    songList("Left", k.left, det, k.shows);
  }
}

function drawCompare() {
  const c = state.data.compare;
  document.getElementById("compare-title").replaceChildren(personLink(c.musician), ": with and without");
  const tiles = document.getElementById("tiles");
  tiles.replaceChildren();
  const tile = (label, value) => {
    const t = html("div", null, tiles, "tile");
    html("div", value, t, "big");
    html("div", null, t, "muted").append(...linkedText(label, [["person", c.musician]]));
  };
  tile(`shows with ${c.musician}`, c.with_shows);
  tile("other shows, same months", c.without_shows);
  tile("songs per show, with", c.with_songs.toFixed(1));
  tile("songs per show, without", c.without_songs.toFixed(1));
  const tested = c.songs.length, below = c.songs.filter((s) => s[3] < 0.05).length;
  document.getElementById("compare-lede").textContent =
    `Songs sorted by how unlikely their split is if a song were equally likely in every one of these shows. ` +
    `${tested} songs tested: chance alone would put about ${Math.round(tested * 0.05)} below 5%; ${below} ${below === 1 ? "is" : "are"}.`;
  const body = document.getElementById("compare");
  body.replaceChildren();
  for (const [song, a, b, p] of [...c.songs].sort((x, y) => x[3] - y[3] || x[0].localeCompare(y[0])).slice(0, 20)) {
    const tr = html("tr", null, body);
    html("td", null, tr).append(songLink(song));
    html("td", `${a} · ${Math.round((a / c.with_shows) * 100)}%`, tr, "num nowrap");
    html("td", `${b} · ${Math.round((b / c.without_shows) * 100)}%`, tr, "num nowrap");
    html("td", p < 0.001 ? "<0.1%" : `${(p * 100).toFixed(p < 0.1 ? 1 : 0)}%`, tr, "num");
  }
}

async function main() {
  try {
    const res = await fetch("data/lineup.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  drawStints();
  drawChanges();
  drawKeyboards();
  drawCompare();
  document.getElementById("once").onchange = drawKeyboards;
  window.addEventListener("resize", () => drawStints());
  const n = state.data.notes;
  document.getElementById("notes").replaceChildren(...linkedText(
    `Presence comes from each show's personnel facts, which name the band members and no guests other than Bruce Hornsby. ` +
    `A stint survives an absence of up to ${n.max_absence} shows; a stint under ${n.min_stint} shows is treated as a guest spot. ` +
    `A change is dated at the first show of a stint (joined) or the first show after one ends (left). ` +
    `A keyboard chair is the set of keyboard players inside a stint at a show, so one chair's dates can enclose another's (Pigpen alone around Pigpen with Tom Constanten); shows with no personnel facts belong to no chair; a song arrived in the chair of its first show and left in the chair of its last, ` +
    `and a song still played in the band's last ${n.still_months} months has not left. Songs arriving or leaving at the same time as a player is observed, not a claim that the player caused it. ` +
    `Chance is a two-sided hypergeometric test per song, with no correction for testing many songs; the count against chance above is the check.`,
    [["person", "Bruce Hornsby"], ["person", "Tom Constanten"]]));
}

main();
