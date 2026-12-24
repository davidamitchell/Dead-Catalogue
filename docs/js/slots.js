// Slots: where in a show each song was played, by year. Reads data/slots.json,
// built by `python -m src.main site`.
"use strict";

const LABELS = {
  show_opener: "Show opener",
  set_opener: "Set opener",
  mid_set: "Mid-set",
  set_closer: "Set closer",
  encore: "Encore",
  unlabelled: "No set label",
};
const LEADERS = 8;
const state = { data: null, song: null };

function html(tag, text, parent, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (cls) node.className = cls;
  if (parent) parent.appendChild(node);
  return node;
}

function totals(song) {
  const t = state.data.slots.map(() => 0);
  for (const counts of Object.values(song.years)) counts.forEach((n, i) => { t[i] += n; });
  return t;
}

// Slots this data actually uses; a slot no song ever lands in is left off the key.
function used() {
  return state.data.slots.map((s, i) => i).filter((i) => state.data.songs.some((song) => totals(song)[i] > 0));
}

// Categorical slots 1 to 5 in show order; a play with no set label is neutral grey.
function colour(i, k) {
  return state.data.slots[i] === "unlabelled" ? "var(--text-secondary)" : `var(--series-${k + 1})`;
}

function pct(n, d) { return `${Math.round((n / d) * 100)}%`; }

function drawLeaders() {
  const box = document.getElementById("leaders");
  box.replaceChildren();
  for (const i of used()) {
    const slot = state.data.slots[i];
    if (slot === "mid_set") continue;
    const section = html("div", null, box);
    html("h3", LABELS[slot], section);
    const ranked = state.data.songs
      .map((song) => ({ song, n: totals(song)[i] }))
      .filter((x) => x.n > 0)
      .sort((a, b) => b.n - a.n || a.song.name.localeCompare(b.song.name))
      .slice(0, LEADERS);
    const table = html("table", null, html("div", null, section, "scroll"));
    const body = html("tbody", null, table);
    for (const { song, n } of ranked) {
      const tr = html("tr", null, body);
      const b = html("button", song.name, html("td", null, tr), "link");
      b.type = "button";
      b.onclick = () => pick(song);
      html("td", String(n), tr, "num");
      html("td", `${pct(n, song.plays)} of its plays`, tr, "muted");
    }
  }
}

function drawSong() {
  const song = state.song;
  const min = state.data.notes.min_plays;
  const slots = used();
  document.getElementById("song-head").textContent = song.name;
  const t = totals(song);
  document.getElementById("song-summary").textContent = song.plays < min
    ? `Only ${song.plays} plays, too few to say where it belonged.`
    : `${song.plays} plays: ` + slots.filter((i) => t[i]).map((i) => `${LABELS[state.data.slots[i]].toLowerCase()} ${pct(t[i], song.plays)}`).join(", ") + ".";

  const key = document.getElementById("key");
  key.replaceChildren();
  slots.forEach((i, k) => {
    const item = html("span", null, key);
    html("i", null, item).style.background = colour(i, k);
    item.append(LABELS[state.data.slots[i]]);
  });

  const body = document.getElementById("year-rows");
  body.replaceChildren();
  for (const [year, counts] of Object.entries(song.years)) {
    const n = counts.reduce((a, b) => a + b, 0);
    const tr = html("tr", null, body);
    html("td", year, tr);
    const cell = html("td", null, tr);
    if (n < min) {
      html("span", `fewer than ${min} plays`, cell, "muted");
    } else {
      const stack = html("div", null, cell, "stack");
      slots.forEach((i, k) => {
        if (!counts[i]) return;
        const seg = html("span", null, stack);
        seg.style.flex = String(counts[i]);
        seg.style.background = colour(i, k);
        seg.title = `${LABELS[state.data.slots[i]]}: ${counts[i]} of ${n}`;
      });
    }
    html("td", String(n), tr, "num");
  }

  const hist = document.getElementById("hist");
  hist.replaceChildren();
  const max = Math.max(1, ...song.position);
  song.position.forEach((n, i) => {
    const bar = html("span", null, hist);
    bar.style.height = `${(n / max) * 100}%`;
    bar.title = `${i * 10} to ${(i + 1) * 10}% of the way through the show: ${n} plays`;
  });
  document.getElementById("hist-sub").textContent = `Plays of ${song.name} by tenth of the show (count), first song to last, all years`;
  hist.setAttribute("aria-label", `Plays of ${song.name} by tenth of the show, first to last: ${song.position.join(", ")}`);

  const head = document.getElementById("table-head");
  head.replaceChildren();
  const hr = html("tr", null, head);
  html("th", "Year", hr);
  for (const i of slots) html("th", LABELS[state.data.slots[i]], hr, "num");
  const rows = document.getElementById("table-rows");
  rows.replaceChildren();
  for (const [year, counts] of Object.entries(song.years)) {
    const tr = html("tr", null, rows);
    html("td", year, tr);
    for (const i of slots) html("td", String(counts[i]), tr, "num");
  }
}

// One square per show with a labelled first set, a row per opening song: the commonest
// named (each opening at least twice, at most six), the rest as "other".
const OPENER_ROWS = 6;
const HANDOVER_ROWS = 15;
function drawOpeners(year) {
  const list = state.data.openers[year];
  const total = list.reduce((n, [, c]) => n + c, 0);
  const named = list.filter(([, c], i) => c >= 2 && i < OPENER_ROWS);
  const rest = list.slice(named.length);
  const other = rest.reduce((n, [, c]) => n + c, 0);
  const thin = total < state.data.notes.small_year;
  document.getElementById("op-sub").textContent =
    `${year}: ${total} shows with a labelled first set, ${list.length} different openers${thin ? `; few shows, so read with care` : ""}`;
  const box = document.getElementById("op-rows");
  box.replaceChildren();
  const rows = [...named.map(([name, c]) => [name, c, false]), ...(other ? [[`${rest.length} other ${rest.length === 1 ? "song" : "songs"}`, other, true]] : [])];
  for (const [name, c, isOther] of rows) {
    const row = html("div", null, box, isOther ? "w-row other" : "w-row");
    html("div", `${name}: ${c} of ${total} (${pct(c, total)})`, row, "w-name");
    const sq = html("div", null, row, "w-sq");
    sq.setAttribute("aria-hidden", "true");
    for (let k = 0; k < c; k++) html("i", null, sq);
  }
}

function pick(song) {
  state.song = song;
  drawSong();
  document.getElementById("song-head").scrollIntoView({ behavior: "smooth", block: "start" });
}

async function main() {
  try {
    const res = await fetch("data/slots.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  const list = document.getElementById("song-names");
  for (const song of state.data.songs) html("option", null, list).value = song.name;
  const find = document.getElementById("find");
  find.onchange = () => {
    const q = find.value.trim().toLowerCase();
    if (!q) return;
    const song = state.data.songs.find((s) => s.name.toLowerCase() === q)
      || state.data.songs.find((s) => s.name.toLowerCase().includes(q));
    if (song) pick(song);
    else document.getElementById("song-summary").textContent = `No song matches "${find.value.trim()}".`;
  };
  drawLeaders();
  // Openers of one year (W-0130), the year kept in the address (?year=) by replaceState.
  const opYears = Object.keys(state.data.openers);
  const opSel = document.getElementById("op-year");
  for (const y of opYears) html("option", y, opSel).value = y;
  const asked = new URL(location.href).searchParams.get("year");
  opSel.value = opYears.includes(asked) ? asked : (opYears.includes("1973") ? "1973" : opYears[0]);
  opSel.onchange = () => {
    const url = new URL(location.href);
    url.searchParams.set("year", opSel.value);
    history.replaceState(null, "", url);
    drawOpeners(opSel.value);
  // What opened set two after each set-one closer (W-0139), the closer kept in the address.
  const byCloser = new Map();
  for (const [a, b, n, e] of state.data.handovers) {
    if (!byCloser.has(a)) byCloser.set(a, []);
    byCloser.get(a).push([b, n, e]);
  }
  const closers = [...byCloser.entries()]
    .map(([a, rows]) => [a, rows.reduce((t, r) => t + r[1], 0)])
    .sort((x, y) => y[1] - x[1] || x[0].localeCompare(y[0]));
  const hbSel = document.getElementById("hb-closer");
  for (const [a, n] of closers) html("option", `${a} (${n})`, hbSel).value = a;
  const askedCloser = new URL(location.href).searchParams.get("closer");
  hbSel.value = byCloser.has(askedCloser) ? askedCloser : closers[0][0];
  const drawHandover = () => {
    const rows = byCloser.get(hbSel.value);
    const total = rows.reduce((t, r) => t + r[1], 0);
    document.getElementById("hb-sub").textContent =
      `${hbSel.value} closed set one in ${total} shows with a second set; set two opened with ${rows.length} different songs`;
    const body = document.getElementById("hb-rows");
    body.replaceChildren();
    for (const [b, n, e] of rows.slice(0, HANDOVER_ROWS)) {
      const tr = html("tr", null, body);
      html("td", b, tr);
      html("td", String(n), tr, "num");
      html("td", e > 0 ? `${(n / e).toFixed(1)}×` : "", tr, "num muted");
    }
  };
  hbSel.onchange = () => {
    const url = new URL(location.href);
    url.searchParams.set("closer", hbSel.value);
    history.replaceState(null, "", url);
    drawHandover();
  };
  drawHandover();
  };
  drawOpeners(opSel.value);
  // What opened set two after each set-one closer (W-0139), the closer kept in the address.
  const byCloser = new Map();
  for (const [a, b, n, e] of state.data.handovers) {
    if (!byCloser.has(a)) byCloser.set(a, []);
    byCloser.get(a).push([b, n, e]);
  }
  const closers = [...byCloser.entries()]
    .map(([a, rows]) => [a, rows.reduce((t, r) => t + r[1], 0)])
    .sort((x, y) => y[1] - x[1] || x[0].localeCompare(y[0]));
  const hbSel = document.getElementById("hb-closer");
  for (const [a, n] of closers) html("option", `${a} (${n})`, hbSel).value = a;
  const askedCloser = new URL(location.href).searchParams.get("closer");
  hbSel.value = byCloser.has(askedCloser) ? askedCloser : closers[0][0];
  const drawHandover = () => {
    const rows = byCloser.get(hbSel.value);
    const total = rows.reduce((t, r) => t + r[1], 0);
    document.getElementById("hb-sub").textContent =
      `${hbSel.value} closed set one in ${total} shows with a second set; set two opened with ${rows.length} different songs`;
    const body = document.getElementById("hb-rows");
    body.replaceChildren();
    for (const [b, n, e] of rows.slice(0, HANDOVER_ROWS)) {
      const tr = html("tr", null, body);
      html("td", b, tr);
      html("td", String(n), tr, "num");
      html("td", e > 0 ? `${(n / e).toFixed(1)}×` : "", tr, "num muted");
    }
  };
  hbSel.onchange = () => {
    const url = new URL(location.href);
    url.searchParams.set("closer", hbSel.value);
    history.replaceState(null, "", url);
    drawHandover();
  };
  drawHandover();
  state.song = state.data.songs[0];
  drawSong();
  const n = state.data.notes;
  document.getElementById("notes").textContent =
    `From ${n.shows_with_setlist} shows with a setlist. The first song of a show is its opener whatever its set; any song in an encore set is an encore; ` +
    `otherwise the first and last songs of a set open and close it. ${n.segments.join(", ")} are left out, so a song just before Drums closes its set; soundcheck sets are skipped, and sets marked as a partial show have no slots ("no set label"). ` +
    `Years with fewer than ${n.min_plays} plays are left blank. Counts are observed. ` +
    `After the set break: shows with a set labelled first and one labelled second; "against chance" divides the shows by what chance gives when each closer and opener keeps its count within its decade.`;
}

main();
