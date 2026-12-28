// Setlist search (W-0126): filters every performance in the resolved setlists by song, the song
// before or after it in the set, set, segue and year range; groups the matches by song, show or
// year. The filters are kept in the address with replaceState, so Back still leaves the page.
// Reads data/shows.json, built by `python -m src.main site`.
"use strict";

const PAGE = 100;
const FIELDS = ["song", "before", "after", "set", "segue", "from", "to", "group"];

function html(tag, text, parent, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (cls) node.className = cls;
  if (parent) parent.appendChild(node);
  return node;
}

function rowsOf(data) {
  // One row per performance: its show, set, song, the songs either side in the set and the segues.
  const rows = [];
  data.shows.forEach((show, at) => {
    for (const [label, items] of show[5]) {
      items.forEach(([song, segue, segment], i) => {
        if (segment) return;
        const prev = items[i - 1], next = items[i + 1];
        rows.push({ at, year: +show[0].slice(0, 4), set: label, song,
          before: prev ? prev[0] : -1, after: next ? next[0] : -1,
          out: !!segue && !!next, into: !!(prev && prev[1]) });
      });
    }
  });
  return rows;
}

function main(data) {
  const rows = rowsOf(data);
  const byName = new Map(data.songs.map((n, i) => [n.toLowerCase(), i]));
  const names = document.getElementById("names");
  for (const n of [...data.songs].sort()) html("option", null, names).value = n;
  const sets = document.getElementById("set");
  const counted = new Map();
  for (const show of data.shows) for (const [label] of show[5]) counted.set(label, (counted.get(label) || 0) + 1);
  for (const [label] of [...counted].sort((a, b) => b[1] - a[1])) html("option", label, sets).value = label;
  const years = rows.map((r) => r.year);
  const first = Math.min(...years), last = Math.max(...years);
  for (const id of ["from", "to"]) Object.assign(document.getElementById(id), { min: first, max: last });

  const field = (id) => document.getElementById(id);
  const params = new URL(location.href).searchParams;
  for (const id of FIELDS) if (params.has(id)) field(id).value = params.get(id);
  if (!field("from").value) field("from").value = first;
  if (!field("to").value) field("to").value = last;
  let shown = PAGE;

  function run() {
    const url = new URL(location.href);
    url.search = "";
    for (const id of FIELDS) {
      const v = field(id).value.trim();
      const plain = (id === "from" && +v === first) || (id === "to" && +v === last) || (id === "group" && v === "song");
      if (v && !plain) url.searchParams.set(id, v);
    }
    history.replaceState(null, "", url);

    const pick = (id) => {
      const v = field(id).value.trim().toLowerCase();
      return v ? (byName.has(v) ? byName.get(v) : null) : undefined;
    };
    const song = pick("song"), before = pick("before"), after = pick("after");
    const total = document.getElementById("total");
    const list = document.getElementById("results");
    list.replaceChildren();
    const unknown = ["song", "before", "after"].filter((id) => pick(id) === null);
    if (unknown.length) {
      total.textContent = `No song by that name: ${unknown.map((id) => field(id).value).join(", ")}`;
      document.getElementById("more").hidden = true;
      return;
    }
    const set = field("set").value, segue = field("segue").value;
    const from = +field("from").value || first, to = +field("to").value || last;
    const hit = rows.filter((r) =>
      r.year >= from && r.year <= to &&
      (song === undefined || r.song === song) &&
      (before === undefined || r.before === before) &&
      (after === undefined || r.after === after) &&
      (!set || r.set === set) &&
      (!segue || (segue === "out" ? r.out : segue === "in" ? r.into : !r.out && !r.into)));
    const showsHit = new Set(hit.map((r) => r.at));
    const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
    total.textContent = from > to
      ? `The years run backwards: from ${from} to ${to}`
      : `${plural(hit.length, "performance")} in ${plural(showsHit.size, "show")}`;

    const group = field("group").value;
    const groups = new Map();
    for (const r of hit) {
      const key = group === "song" ? r.song : group === "show" ? r.at : r.year;
      groups.set(key, (groups.get(key) || 0) + 1);
    }
    let ordered = [...groups];
    if (group === "song") ordered.sort((a, b) => b[1] - a[1] || data.songs[a[0]].localeCompare(data.songs[b[0]]));
    else ordered.sort((a, b) => a[0] - b[0]);
    for (const [key, n] of ordered.slice(0, shown)) {
      const li = html("li", null, list);
      if (group === "show") {
        const [date, k, venue] = data.shows[key];
        const a = html("a", null, li);
        const mark = song !== undefined ? `?song=${encodeURIComponent(data.songs[song])}` : "";
        a.href = `show.html${mark}#${showId(date, k)}`;
        html("span", null, a).append(showWhen(date, k), ` · ${venue}`);
        html("span", n, a, "count");
      } else {
        const row = html("span", null, li, "row");
        html("span", null, row).append(group === "song" ? songLink(data.songs[key]) : yearLink(key));
        html("span", n, row, "count");
      }
    }
    const more = document.getElementById("more");
    more.hidden = ordered.length <= shown;
    more.textContent = `Show more (${shown} of ${ordered.length})`;
  }

  document.getElementById("form").addEventListener("input", () => { shown = PAGE; run(); });
  document.getElementById("form").addEventListener("submit", (e) => e.preventDefault());
  document.getElementById("more").onclick = () => { shown += PAGE; run(); };
  run();
  document.getElementById("notes").textContent =
    "Each row is one performance in the setlist the catalogue chose for the show. Drums, Space and other segments are not rows themselves, but can be the song before or after. Before and after look only within the same set.";
}

fetch("data/shows.json")
  .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
  .then((data) => linksReady.then(() => main(data)))
  .catch((err) => { document.getElementById("notes").textContent = `The data file did not load (${err.message}). Build it with: python -m src.main site`; });
