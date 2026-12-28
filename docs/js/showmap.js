// Show map and eras. Reads data/showmap.json, built by `python -m src.main site`.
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

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function rgb(hex) {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

// Sequential: one hue, from a light tint of series 1 (first year) to series 1 itself.
function yearColour(t) {
  const end = rgb(cssVar("--series-1")), start = rgb(cssVar("--grid"));
  const s = 0.2 + 0.8 * t;
  return `rgb(${start.map((a, i) => Math.round(a + (end[i] - a) * s)).join(",")})`;
}

function day(date) {
  return Date.UTC(+date.slice(0, 4), +date.slice(5, 7) - 1, +(date.slice(8, 10) || 1)) / 864e5;
}

function drawMap() {
  const svg = document.getElementById("map");
  const shows = state.data.shows;
  const W = Math.max(320, Math.round(svg.parentElement.clientWidth)), H = Math.min(W, 640);
  const M = 12;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  const xs = shows.map((s) => s[4]), ys = shows.map((s) => s[5]);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  // One scale for both axes, so distance on screen is true to the map.
  const k = Math.min((W - 2 * M) / (x1 - x0), (H - 2 * M) / (y1 - y0));
  const ox = (W - k * (x1 - x0)) / 2, oy = (H - k * (y1 - y0)) / 2;
  const x = (v) => ox + (v - x0) * k;
  const y = (v) => H - oy - (v - y0) * k;
  const first = +shows[0][0].slice(0, 4), last = +shows[shows.length - 1][0].slice(0, 4);
  const points = shows.map((s) => {
    const px = x(s[4]), py = y(s[5]);
    const picked = state.picked === s;
    el("circle", {
      cx: px, cy: py, r: picked ? 6 : 3,
      fill: picked ? "var(--series-2)" : yearColour((+s[0].slice(0, 4) - first) / (last - first)),
      stroke: picked ? "var(--surface-1)" : "none", "stroke-width": 2,
    }, svg);
    return { s, px, py };
  });
  const sel = points.find((p) => p.s === state.picked);
  if (sel) markSelected(svg, { cx: sel.px, cy: sel.py, r: 6, fill: "var(--series-2)" }, sel.s[0], W, H);
  document.getElementById("map-sub").textContent = `Shows with a full setlist, placed by songs in common, coloured by year, ${first} to ${last}`;
  svg.setAttribute("aria-label", `${shows.length} shows placed by setlist similarity, coloured by year from ${first} to ${last}`);
  const tip = document.getElementById("tip");
  const nearest = (evt) => {
    const box = svg.getBoundingClientRect();
    const sx = ((evt.clientX - box.left) / box.width) * W, sy = ((evt.clientY - box.top) / box.height) * H;
    let best = null, bestD = Infinity;
    for (const p of points) {
      const d = (p.px - sx) ** 2 + (p.py - sy) ** 2;
      if (d < bestD) { bestD = d; best = p; }
    }
    return bestD <= (20 * (W / box.width)) ** 2 ? best : null;
  };
  svg.onpointermove = (evt) => {
    const p = nearest(evt);
    if (!p) { tip.style.display = "none"; return; }
    tip.textContent = `${p.s[0]} · ${p.s[2]}${p.s[3] ? ", " + p.s[3] : ""}`;
    const box = svg.getBoundingClientRect();
    tip.style.left = `${Math.min((p.px / W) * box.width + 12, box.width - 260)}px`;
    tip.style.top = `${(p.py / H) * box.height + 12}px`;
    tip.style.display = "block";
  };
  svg.onpointerleave = () => { tip.style.display = "none"; };
  svg.onclick = (evt) => {
    const p = nearest(evt);
    if (!p) return;
    state.picked = p.s;
    document.getElementById("picked").replaceChildren("Picked: ", showLink(p.s[0], p.s[1]), ` · ${p.s[2]}${p.s[3] ? ", " : ""}`, ...placeNodes(p.s[3]));
    drawMap();
  };
  const key = document.getElementById("key");
  key.replaceChildren();
  for (const yr of [first, Math.round((first + last) / 2), last]) {
    const item = html("span", null, key);
    html("i", null, item).style.background = yearColour((yr - first) / (last - first));
    item.append(String(yr));
  }
}

function drawEras() {
  const svg = document.getElementById("eras");
  const { eras, lineup } = state.data;
  const W = Math.max(320, Math.round(svg.parentElement.clientWidth)), H = 90;
  const M = { left: 8, right: 8, top: 18, bottom: 24 };
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.replaceChildren();
  const t0 = day(`${eras[0][0]}-01`), t1 = day(`${eras[eras.length - 1][1]}-28`);
  const x = (d) => M.left + ((day(d) - t0) / (t1 - t0)) * (W - M.left - M.right);
  eras.forEach(([start, end, shows], k) => {
    const r = el("rect", {
      x: x(`${start}-01`), y: M.top, width: Math.max(1, x(`${end}-28`) - x(`${start}-01`) - 2), height: H - M.top - M.bottom,
      rx: 4, fill: "var(--series-1)", "fill-opacity": k % 2 ? 0.45 : 0.85,
    }, svg);
    el("title", {}, r).textContent = `${start} to ${end}: ${shows} shows`;
  });
  lineup.forEach(([date]) => {
    el("line", { x1: x(date), x2: x(date), y1: M.top - 6, y2: H - M.bottom + 4, stroke: "var(--series-2)", "stroke-width": 2 }, svg);
  });
  const axis = el("g", { class: "axis" }, svg);
  for (let yr = Math.ceil(+eras[0][0].slice(0, 4) / 5) * 5; yr <= +eras[eras.length - 1][1].slice(0, 4); yr += 5) {
    const px = x(`${yr}-01-01`);
    const anchor = px < 20 ? "start" : px > W - 20 ? "end" : "middle";
    el("text", { x: px, y: H - 6, "text-anchor": anchor }, axis).textContent = yr;
  }
  el("text", { x: M.left, y: 12, class: "axis" }, svg).textContent = "Eras in blue; lineup changes in orange";
  svg.setAttribute("aria-label", `${eras.length} eras and ${lineup.length} lineup changes on a timeline`);

  const body = document.getElementById("era-rows");
  body.replaceChildren();
  for (const [start, end, shows] of eras) {
    const tr = html("tr", null, body);
    html("td", null, tr, "names").append(yearLink(start), " to ", yearLink(end));
    html("td", String(shows), tr, "num");
    const near = lineup
      .map(([date, joined, left]) => ({ date, joined, left, gap: Math.round(day(date) - day(`${start}-01`)) }))
      .sort((a, b) => Math.abs(a.gap) - Math.abs(b.gap))[0];
    const who = [...near.joined.map((m) => [m, "joins"]), ...near.left.map((m) => [m, "leaves"])]
      .flatMap(([m, did], i) => [i ? "; " : ", ", personLink(m), ` ${did}`]);
    const when = near.gap === 0 ? "the same day" : `${Math.abs(near.gap)} ${Math.abs(near.gap) === 1 ? "day" : "days"} ${near.gap > 0 ? "after" : "before"} the era starts`;
    html("td", null, tr, Math.abs(near.gap) > 180 ? "names muted" : "names").append(showLink(near.date), ...who, `: ${when}`);
  }
}

function render() {
  drawMap();
  drawEras();
  drawHow();
}

// The method panel: what is counted, what it is compared with, the settings with their values,
// and the limits. The values come from the built data, which takes them from config/explore.yaml.
function drawHow() {
  const n = state.data.notes;
  document.getElementById("how-counted").textContent =
    `${state.data.shows.length} of the ${n.shows_with_setlist} shows with a setlist have at least ${n.min_songs} songs and are placed. ` +
    `For the eras, each month's share of shows that played each song.`;
  document.getElementById("how-compared").replaceChildren(...linkedText(
    `Each pair of shows: distance is 1 minus the share of songs they have in common, flattened to two dimensions (classical scaling). ` +
    `Each month against the months around it: an era ends where the mix shifts most (PELT on the months' principal components). ` +
    `Lineup changes are dated at the show where they happened (see Lineup); gaps are measured from the first of the era's month.`,
    [["page", "Lineup", "lineup.html"]]));
  const settings = document.getElementById("how-settings");
  settings.replaceChildren();
  for (const line of [
    `Shows placed: at least ${n.min_songs} songs`,
    `Months with fewer than ${n.min_shows} shows merged into the next`,
    `Principal components: ${n.components}`,
    `Shortest era: ${n.min_segment} months`,
    "Penalty per change: components times the log of the number of months",
  ]) html("li", line, settings);
  document.getElementById("how-limits").textContent =
    `The flat map keeps distances only roughly, so two shows side by side may share few songs. ` +
    `The number of eras depends on the settings above. Whether the eras line up with lineup changes more than chance is not yet tested.`;
  const list = document.getElementById("how-measures");
  list.replaceChildren();
  for (const id of ["map-distance", "era"]) {
    const m = MEASURES.find((x) => x.id === id);
    const dt = html("dt", null, list);
    dt.append(measureLink(id, m.name));
    dt.id = `how-${id}`;
    html("dd", `${m.counts} High: ${m.high} Low: ${m.low}`, list);
  }
}

// "?" opens the closed panel at that measure's line; nothing is added to the history.
function wireQuestions() {
  for (const b of document.querySelectorAll("button.q")) {
    b.onclick = () => {
      document.getElementById("how").open = true;
      document.getElementById(`how-${b.dataset.measure}`).scrollIntoView({ behavior: "smooth", block: "center" });
    };
  }
}

async function main() {
  try {
    const res = await fetch("data/showmap.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  render();
  wireQuestions();
  let pending = null;
  window.addEventListener("resize", () => { clearTimeout(pending); pending = setTimeout(render, 150); });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", render);
}

main();
