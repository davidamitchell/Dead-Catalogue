// Year in review: the year's figures, a calendar read by press and hold, then drag, and the year's
// shows as a list. Reads data/years.json, built by `python -m src.main site`.
"use strict";

const SVG_NS = "http://www.w3.org/2000/svg";
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const state = { data: null, year: null };

function html(tag, text, parent, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (cls) node.className = cls;
  if (parent) parent.appendChild(node);
  return node;
}

function el(name, attrs = {}, parent = null) {
  const node = document.createElementNS(SVG_NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (parent) parent.appendChild(node);
  return node;
}

function median(xs) {
  const s = [...xs].sort((a, b) => a - b);
  if (!s.length) return 0;
  const m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

function figures(y) {
  if (!y) return null;
  return { shows: y.shows.length, songs: y.songs, debuts: y.debuts.length, length: median(y.shows.map((s) => s[4])) };
}

function tile(parent, label, value, before) {
  const box = html("div", null, parent, "tile");
  html("div", String(value), box, "big");
  html("div", label, box);
  if (before !== null && before !== undefined) {
    const d = value - before;
    html("div", d === 0 ? "same as the year before" : `${d > 0 ? "+" : "−"}${Math.abs(d)} on the year before`, box, "muted");
  }
}

const describe = (s) => `${s[0]}: ${s[2]}${s[3] ? ", " + s[3] : ""}, ${s[4]} songs${s[5] ? ", released" : ""}`;

// Rule 3: the calendar's days are far smaller than a finger, so it is read by touch-drag-lift.
// The readout sits in a bar at the top of the screen, or at the bottom when the finger is
// near the top, so it is never under the finger; lifting writes the show below the calendar.
function drawCalendar(year, shows) {
  const svg = document.getElementById("calendar");
  const W = Math.max(260, Math.round(svg.parentElement.clientWidth));
  // Rule 6: labels and rows grow with the reader's text size.
  const fs = Math.max(16, parseFloat(getComputedStyle(document.documentElement).fontSize));
  const label = Math.round(fs * 2.75), rowH = Math.round(fs * 1.5), H = 12 * rowH;
  const cell = (W - label) / 31;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("width", W);
  svg.setAttribute("height", H);
  svg.replaceChildren();
  const byDate = new Map();
  for (const s of shows) { if (!byDate.has(s[0])) byDate.set(s[0], []); byDate.get(s[0]).push(s); }
  for (let m = 0; m < 12; m++) {
    el("text", { x: 0, y: m * rowH + rowH / 2 + fs * 0.35, fill: "var(--text-secondary)", "font-size": fs }, svg).textContent = MONTHS[m];
    const days = new Date(Date.UTC(+year, m + 1, 0)).getUTCDate();
    for (let d = 1; d <= days; d++) {
      const date = `${year}-${String(m + 1).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
      el("rect", { x: label + (d - 1) * cell + 0.5, y: m * rowH + 3, width: Math.max(cell - 1, 1), height: rowH - 6, rx: 2,
        fill: byDate.has(date) ? "var(--series-1)" : "var(--grid)", "data-date": date }, svg);
    }
  }
  svg.setAttribute("aria-label", `${shows.length} shows in ${year}; the list below names each one`);
  const readout = document.getElementById("readout");
  const at = (evt) => {
    const box = svg.getBoundingClientRect();
    const sx = ((evt.clientX - box.left) / box.width) * W, sy = ((evt.clientY - box.top) / box.height) * H;
    const m = Math.floor(sy / rowH), d = Math.floor((sx - label) / cell) + 1;
    if (m < 0 || m > 11 || d < 1 || d > 31) return null;
    const date = `${year}-${String(m + 1).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
    return { date, shows: byDate.get(date) || [] };
  };
  const text = (hit) => (hit.shows.length ? hit.shows.map(describe).join("; ") : `${hit.date}: no show`);
  const place = (evt) => {
    readout.className = `readout ${evt.clientY < window.innerHeight / 2 ? "bottom" : "top"}`;
    readout.style.display = "block";
  };
  if (!svg.dataset.hold) {
    svg.dataset.hold = "1";
    holdToRead(svg, {
      move: (evt) => { const hit = svg._at(evt); if (hit) { svg._place(evt); readout.textContent = svg._text(hit); } },
      lift: (evt) => {
        readout.style.display = "none";
        const hit = svg._at(evt);
        const note = document.getElementById("cal-note");
        note.replaceChildren();
        if (!hit) { note.textContent = "Lift your finger on a blue day to keep its show here."; return; }
        if (!hit.shows.length) { note.textContent = svg._text(hit); return; }
        // Principle P2: the kept show stays marked in the calendar.
        // A ring 2px outside the day, so it reads against the page and the empty days (3:1 or more).
        for (const old of svg.querySelectorAll("rect.sel")) old.remove();
        const r = svg.querySelector(`rect[data-date="${hit.date}"]`);
        if (r) {
          const x = +r.getAttribute("x"), y = +r.getAttribute("y"), w = +r.getAttribute("width"), h = +r.getAttribute("height");
          el("rect", { class: "sel", x: x - 2.5, y: y - 2.5, width: w + 5, height: h + 5, rx: 3, fill: "none", stroke: "var(--text-primary)", "stroke-width": 2, "pointer-events": "none" }, svg);
        }
        for (const s of hit.shows) {
          const a = html("a", describe(s), note, "block");
          a.href = showHref(s[0], s[1]);
        }
      },
      cancel: () => { readout.style.display = "none"; },
    });
  }
  svg._at = at; svg._place = place; svg._text = text;
  document.getElementById("cal-note").textContent = "Lift your finger on a blue day to keep its show here.";
}

// Rule 4: every value the calendar shows is also in this list, reachable by tap and keyboard.
function drawList(shows) {
  const box = document.getElementById("shows");
  box.replaceChildren();
  for (const s of shows) {
    const a = html("a", describe(s), box, "block");
    a.href = showHref(s[0], s[1]);
  }
  document.querySelector("#show-list > summary").textContent = `Every show this year, as a list (${shows.length})`;
}

function draw() {
  const years = Object.keys(state.data.years);
  const year = state.year;
  const y = state.data.years[year];
  const prev = state.data.years[String(+year - 1)];
  document.getElementById("year").textContent = year;
  document.getElementById("pick").value = year;
  const step = (y) => y && [`#${y}`, timeNode(y)];
  drawSteps(document.getElementById("steps"), "year", step(years[years.indexOf(year) - 1]), step(years[years.indexOf(year) + 1]));
  const f = figures(y), p = figures(prev);
  document.getElementById("cal-sub").textContent = `Show days in ${year}, by month`;
  document.getElementById("months-sub").textContent = `Shows per month (count), ${year}`;
  const tiles = document.getElementById("tiles");
  tiles.replaceChildren();
  tile(tiles, "shows", f.shows, p && p.shows);
  tile(tiles, "different songs", f.songs, p && p.songs);
  tile(tiles, "debuts", f.debuts, p && p.debuts);
  tile(tiles, "songs in a typical show", f.length, p && p.length);

  drawCalendar(year, y.shows);
  drawList(y.shows);

  // Rule 4: each month's count is printed, not left to a hover title.
  const months = document.getElementById("months");
  months.replaceChildren();
  const mMax = Math.max(1, ...y.months);
  y.months.forEach((n, i) => {
    const col = html("div", null, months, "month");
    html("b", n ? String(n) : "", col);
    html("span", null, col).style.height = `${(n / mMax) * 70}%`;
    html("small", MONTHS[i][0], col);
  });
  months.setAttribute("aria-label", `Shows by month: ${y.months.map((n, i) => `${MONTHS[i]} ${n}`).join(", ")}`);

  const top = document.getElementById("top");
  top.replaceChildren();
  y.top.forEach(([name, n], i) => {
    const tr = html("tr", null, top);
    html("td", null, tr).append(`${i + 1}. `, songLink(name));
    html("td", `${n} of ${f.shows}`, tr, "num");
  });

  const venues = document.getElementById("venues");
  venues.replaceChildren();
  for (const [v, n] of y.venues) {
    const tr = html("tr", null, venues);
    html("td", v, tr);
    html("td", `${n} ${n === 1 ? "show" : "shows"}`, tr, "num");
  }

  document.getElementById("debuts-h").textContent = `Debuts (${y.debuts.length})`;
  document.getElementById("debuts").replaceChildren(...(y.debuts.length ? spaced(y.debuts.map(songLink), ", ") : ["None."]));
  const last = years[years.length - 1];
  document.getElementById("lasts-h").textContent = `Last played (${y.lasts.length})`;
  document.getElementById("lasts").replaceChildren(...(year === last
    ? ["The data ends this year, so no last plays are counted."]
    : y.lasts.length ? spaced(y.lasts.map(songLink), ", ") : ["None."]));

  const picks = document.getElementById("picks");
  picks.replaceChildren();
  const link = (label, date, venue, number, after = "") => {
    const a = html("a", `${label}: ${date}, ${venue}${after}`, picks, "block");
    a.href = showHref(date, number);
  };
  if (y.oddest) {
    const pct = Math.round(y.oddest[2]);
    link("The oddest for its time", y.oddest[0], y.oddest[1], y.oddest[3],
      pct >= 100 ? " (the oddest of the shows around it)" : ` (odder than ${pct}% of the shows around it)`);
  }
  if (y.typical) link("The most typical", y.typical[0], y.typical[1], y.typical[2]);
  if (!y.oddest && !y.typical) picks.textContent = "Too few shows this year to pick either.";
  history.replaceState(null, "", `#${year}`);
}

async function main() {
  try {
    const res = await fetch("data/years.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  const years = Object.keys(state.data.years);
  const pick = document.getElementById("pick");
  for (const y of years) html("option", y, pick).value = y;
  // A link to another year (previous, next, or from another page) moves the address; Back returns.
  const fromHash = () => {
    const wanted = location.hash.slice(1);
    state.year = years.includes(wanted) ? wanted : "1977";
  };
  fromHash();
  window.addEventListener("hashchange", () => { fromHash(); draw(); window.scrollTo(0, 0); });
  pick.onchange = () => { state.year = pick.value; draw(); };
  draw();
  // Redraw only when the width changes: a phone's address bar resizing the height must not end a drag.
  let width = window.innerWidth;
  window.addEventListener("resize", () => {
    if (window.innerWidth === width) return;
    width = window.innerWidth;
    drawCalendar(state.year, state.data.years[state.year].shows);
  });
  document.getElementById("notes").replaceChildren(...linkedText(
    "Counts are of shows with a setlist; a song counts once per show. A typical show is the median number of songs. " +
    "The oddest show is ranked against the shows within a year either side (see Oddities); the most typical is the show whose song-to-song steps fit the rest of the year best (see Song walker).",
    [["page", "Oddities", "oddities.html"], ["page", "Song walker", "walker.html"]]));
}

main();
