// Shows sliced by weekday (W-0118): shows per weekday, the songs most played on the chosen
// weekday against all shows, and that weekday's shows, each a link to One show.
// Reads data/shows.json, built by `python -m src.main site`.
"use strict";

const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const TOP = 10;

function html(tag, text, parent, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (cls) node.className = cls;
  if (parent) parent.appendChild(node);
  return node;
}

const pct = (x) => `${Math.round(100 * x)}%`;

function songSets(show) {
  // Each song once per show; segments and names that matched no song left out.
  return new Set(show[5].flatMap(([, rows]) => rows).filter((r) => !r[2]).map((r) => r[0]));
}

function main(data) {
  const shows = data.shows.map((s) => ({ s, day: new Date(`${s[0]}T00:00:00Z`).getUTCDay(), songs: songSets(s) }));
  const unmatched = (i) => data.songs[i].endsWith("(unmatched)");
  const all = new Map();
  for (const x of shows) for (const i of x.songs) if (!unmatched(i)) all.set(i, (all.get(i) || 0) + 1);
  const perDay = DAYS.map((_, d) => shows.filter((x) => x.day === d));
  const most = Math.max(...perDay.map((xs) => xs.length));

  document.getElementById("count-sub").textContent = `Shows with a setlist on each weekday, ${shows[0].s[0].slice(0, 4)} to ${shows[shows.length - 1].s[0].slice(0, 4)}`;
  const counts = document.getElementById("counts");
  const ch = html("tr", null, html("thead", null, counts));
  html("th", "Weekday", ch); html("th", "Shows", ch, "num"); html("th", "Share", ch, "num"); html("th", "", ch);
  const cb = html("tbody", null, counts);
  perDay.forEach((xs, d) => {
    const tr = html("tr", null, cb);
    html("td", null, tr).append(hereLink(`?day=${DAYS[d].toLowerCase()}`, DAYS[d], () => {
      pick(d);
      document.getElementById("songs-head").scrollIntoView({ behavior: "smooth", block: "start" });
    }));
    html("td", xs.length, tr, "num"); html("td", pct(xs.length / shows.length), tr, "num");
    const bar = html("span", null, html("td", null, tr, "barcell"), "bar");
    bar.style.width = `${Math.round(100 * xs.length / most)}%`;
  });

  const box = document.getElementById("days");
  for (const [d, name] of DAYS.entries()) {
    const b = html("button", name.slice(0, 3), box);
    b.type = "button"; b.dataset.day = d; b.setAttribute("aria-label", name);
    b.onclick = () => pick(d);
  }

  function pick(d) {
    for (const b of box.querySelectorAll("button")) b.setAttribute("aria-pressed", String(+b.dataset.day === d));
    const url = new URL(location.href);
    url.searchParams.set("day", DAYS[d].toLowerCase());
    history.replaceState(null, "", url);
    const xs = perDay[d];
    const on = new Map();
    for (const x of xs) for (const i of x.songs) if (!unmatched(i)) on.set(i, (on.get(i) || 0) + 1);
    const top = [...on.entries()].sort((a, b) => b[1] - a[1] || data.songs[a[0]].localeCompare(data.songs[b[0]])).slice(0, TOP);
    document.getElementById("songs-head").textContent = `${DAYS[d]}: songs`;
    document.getElementById("songs-sub").textContent = `The ${TOP} songs in the most ${DAYS[d]} shows (share of ${xs.length} ${DAYS[d]} shows), and their share of all ${shows.length} shows`;
    const t = document.getElementById("songs");
    t.replaceChildren();
    const h = html("tr", null, html("thead", null, t));
    html("th", "Song", h); html("th", DAYS[d], h, "num"); html("th", "All shows", h, "num");
    const tb = html("tbody", null, t);
    for (const [i, n] of top) {
      const tr = html("tr", null, tb);
      html("td", null, tr).append(songLink(data.songs[i]));
      html("td", pct(n / xs.length), tr, "num");
      html("td", pct(all.get(i) / shows.length), tr, "num");
    }
    document.getElementById("shows-sum").textContent = `Every ${DAYS[d]} show (${xs.length})`;
    const list = document.getElementById("shows");
    list.replaceChildren();
    for (const { s: [date, n, venue] } of xs) {
      const a = html("a", null, html("li", null, list));
      a.href = showHref(date, n);
      a.append(showWhen(date, n));
      html("span", venue, a, "count");
    }
  }

  const asked = DAYS.findIndex((n) => n.toLowerCase() === new URL(location.href).searchParams.get("day"));
  pick(asked >= 0 ? asked : 6);
  document.getElementById("notes").textContent =
    "Weekdays come from the show's date. A song played twice in one show counts once; Drums, Space and other segments are left out.";
}

fetch("data/shows.json")
  .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
  .then((data) => linksReady.then(() => main(data)))
  .catch((err) => { document.getElementById("notes").textContent = `The data file did not load (${err.message}). Build it with: python -m src.main site`; });
