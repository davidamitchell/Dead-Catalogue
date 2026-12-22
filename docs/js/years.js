// Year in review: one year of shows and songs, set against the year before.
// Reads data/years.json, built by `python -m src.main site`.
"use strict";

const MONTHS = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"];
const state = { data: null, year: null };

function html(tag, text, parent, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (cls) node.className = cls;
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
  return {
    shows: y.shows.length,
    songs: y.songs,
    debuts: y.debuts.length,
    length: median(y.shows.map((s) => s[4])),
  };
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

function drawCalendar(year, shows) {
  // One cell per day, weeks as columns, Monday at the top; show days filled.
  const box = document.getElementById("calendar");
  box.replaceChildren();
  const played = new Map(shows.map((s) => [s[0], s]));
  const first = new Date(Date.UTC(+year, 0, 1));
  const offset = (first.getUTCDay() + 6) % 7;
  const days = (Date.UTC(+year + 1, 0, 1) - first) / 864e5;
  box.style.gridTemplateRows = "repeat(7, 1fr)";
  for (let i = 0; i < offset; i++) html("span", null, box, "cal-pad");
  for (let d = 0; d < days; d++) {
    const date = new Date(first.getTime() + d * 864e5).toISOString().slice(0, 10);
    const s = played.get(date);
    const cell = html(s ? "button" : "span", null, box, s ? "cal-day on" : "cal-day");
    cell.title = s ? `${date} · ${s[2]}${s[3] ? ", " + s[3] : ""} (${s[4]} songs)` : date;
    if (s) {
      cell.type = "button";
      cell.setAttribute("aria-label", cell.title);
      cell.onclick = () => { document.getElementById("cal-note").textContent = cell.title; };
    }
  }
  box.setAttribute("aria-label", `${shows.length} show days in ${year}`);
  document.getElementById("cal-note").textContent = "Each square is a day, weeks run left to right; tap a filled day for its show, or press and hold, then drag across the days.";
}

function draw() {
  const years = Object.keys(state.data.years);
  const year = state.year;
  document.getElementById("cal-sub").textContent = `Show days in ${year}, by week`;
  document.getElementById("months-sub").textContent = `Shows per month (count), ${year}`;
  const y = state.data.years[year];
  const prev = state.data.years[String(+year - 1)];
  document.getElementById("year").textContent = year;
  document.getElementById("pick").value = year;
  document.getElementById("prev").disabled = year === years[0];
  document.getElementById("next").disabled = year === years[years.length - 1];
  const f = figures(y), p = figures(prev);
  const tiles = document.getElementById("tiles");
  tiles.replaceChildren();
  tile(tiles, "shows", f.shows, p && p.shows);
  tile(tiles, "different songs", f.songs, p && p.songs);
  tile(tiles, "debuts", f.debuts, p && p.debuts);
  tile(tiles, "songs in a typical show", f.length, p && p.length);

  drawCalendar(year, y.shows);

  const top = document.getElementById("top");
  top.replaceChildren();
  const max = Math.max(1, ...y.top.map((t) => t[1]));
  y.top.forEach(([name, n], i) => {
    const tr = html("tr", null, top);
    html("td", `${i + 1}. ${name}`, tr);
    html("td", `${n} of ${f.shows}`, tr, "num");
    html("span", null, html("td", null, tr, "barcell"), "bar").style.width = `${Math.round((n / max) * 100)}%`;
  });

  const months = document.getElementById("months");
  months.replaceChildren();
  const mMax = Math.max(1, ...y.months);
  y.months.forEach((n, i) => {
    const col = html("div", null, months, "month");
    const bar = html("span", null, col);
    bar.style.height = `${(n / mMax) * 100}%`;
    bar.title = `${n} shows`;
    html("small", MONTHS[i], col);
  });
  months.setAttribute("aria-label", `Shows by month: ${y.months.join(", ")}`);

  const venues = document.getElementById("venues");
  venues.replaceChildren();
  for (const [v, n] of y.venues) {
    const tr = html("tr", null, venues);
    html("td", v, tr);
    html("td", `${n} ${n === 1 ? "show" : "shows"}`, tr, "num");
  }

  document.getElementById("debuts-h").textContent = `Debuts (${y.debuts.length})`;
  document.getElementById("debuts").textContent = y.debuts.join(", ") || "None.";
  const last = years[years.length - 1];
  document.getElementById("lasts-h").textContent = `Last played (${y.lasts.length})`;
  document.getElementById("lasts").textContent = year === last
    ? "The data ends this year, so no last plays are counted."
    : y.lasts.join(", ") || "None.";

  const picks = document.getElementById("picks");
  picks.replaceChildren();
  const link = (parent, date, venue, number) => {
    const a = html("a", `${date}, ${venue}`, parent);
    a.href = `show.html#${date}${number > 1 ? `-${number}` : ""}`;
  };
  if (y.oddest) {
    const d = html("div", "The oddest for its time: ", picks);
    link(d, y.oddest[0], y.oddest[1], y.oddest[3]);
    const pct = Math.round(y.oddest[2]);
    d.append(pct >= 100 ? " (the oddest of the shows around it)." : ` (odder than ${pct}% of the shows around it).`);
  }
  if (y.typical) {
    const d = html("div", "The most typical: ", picks);
    link(d, y.typical[0], y.typical[1], y.typical[2]);
  }
  if (!y.oddest && !y.typical) picks.textContent = "Too few shows this year to pick either.";
  history.replaceState(null, "", `#${year}`);
  const other = document.getElementById("other-b");
  if (other) other.href = `years-b.html#${year}`;
}

async function main() {
  try {
    const res = await fetch("data/years.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  const years = Object.keys(state.data.years);
  const pick = document.getElementById("pick");
  for (const y of years) html("option", y, pick).value = y;
  const wanted = location.hash.slice(1);
  state.year = years.includes(wanted) ? wanted : "1977";
  pick.onchange = () => { state.year = pick.value; draw(); };
  document.getElementById("prev").onclick = () => { state.year = years[years.indexOf(state.year) - 1]; draw(); };
  document.getElementById("next").onclick = () => { state.year = years[years.indexOf(state.year) + 1]; draw(); };
  draw();
  document.getElementById("notes").textContent =
    "Counts are of shows with a setlist; a song counts once per show. A typical show is the median number of songs. " +
    "The oddest show is ranked against the shows within a year either side (see Oddities); the most typical is the show whose song-to-song steps fit the rest of the year best (see Song walker).";
}

main();
