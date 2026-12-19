// Slots, version B (W-0092): the content of slots.js, laid out to pass every rule in the
// interface-design skill. Reads data/slots.json, built by `python -m src.main site`.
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

function used() {
  return state.data.slots.map((s, i) => i).filter((i) => state.data.songs.some((song) => totals(song)[i] > 0));
}

function colour(i, k) {
  return state.data.slots[i] === "unlabelled" ? "var(--text-secondary)" : `var(--series-${k + 1})`;
}

function pct(n, d) { return `${Math.round((n / d) * 100)}%`; }

// Rules 1 and 2: each leader is a full-width 78px button inside a slot that opens on tap.
function drawLeaders() {
  const box = document.getElementById("leaders");
  box.replaceChildren();
  for (const i of used()) {
    const slot = state.data.slots[i];
    if (slot === "mid_set") continue;
    const details = html("details", null, box, "list");
    html("summary", LABELS[slot], details);
    const ranked = state.data.songs
      .map((song) => ({ song, n: totals(song)[i] }))
      .filter((x) => x.n > 0)
      .sort((a, b) => b.n - a.n || a.song.name.localeCompare(b.song.name))
      .slice(0, LEADERS);
    for (const { song, n } of ranked) {
      const b = html("button", `${song.name}: ${n} ${n === 1 ? "time" : "times"}, ${pct(n, song.plays)} of its plays`, details, "block");
      b.type = "button";
      b.onclick = () => pick(song, true);
    }
  }
}

// Rule 4: every count the bars show is printed beside them; nothing waits for a hover.
function drawSong() {
  const song = state.song;
  const min = state.data.notes.min_plays;
  const slots = used();
  document.getElementById("song-head").textContent = song.name;
  document.getElementById("pick").value = song.name;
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

  const rows = document.getElementById("year-rows");
  rows.replaceChildren();
  for (const [year, counts] of Object.entries(song.years)) {
    const n = counts.reduce((a, b) => a + b, 0);
    const row = html("div", null, rows, "b-year");
    html("strong", `${year}: ${n} ${n === 1 ? "play" : "plays"}`, row);
    if (n < min) {
      html("div", `Fewer than ${min} plays, so left blank.`, row, "muted");
      continue;
    }
    const stack = html("div", null, row, "stack");
    stack.setAttribute("aria-hidden", "true");
    const parts = [];
    slots.forEach((i, k) => {
      if (!counts[i]) return;
      const seg = html("span", null, stack);
      seg.style.flex = String(counts[i]);
      seg.style.background = colour(i, k);
      parts.push(`${LABELS[state.data.slots[i]].toLowerCase()} ${counts[i]}`);
    });
    html("div", parts.join(", "), row);
  }

  const hist = document.getElementById("hist");
  hist.replaceChildren();
  const max = Math.max(1, ...song.position);
  song.position.forEach((n, i) => {
    const row = html("div", null, hist, "b-pos");
    html("span", `${i * 10} to ${(i + 1) * 10}%`, row);
    const track = html("span", null, row);
    html("span", null, track, "bar").style.width = `${(n / max) * 100}%`;
    html("span", String(n), row, "num");
  });

  const head = document.getElementById("table-head");
  head.replaceChildren();
  const hr = html("tr", null, head);
  html("th", "Year", hr);
  for (const i of slots) html("th", LABELS[state.data.slots[i]], hr, "num");
  const body = document.getElementById("table-rows");
  body.replaceChildren();
  for (const [year, counts] of Object.entries(song.years)) {
    const tr = html("tr", null, body);
    html("td", year, tr);
    for (const i of slots) html("td", String(counts[i]), tr, "num");
  }
}

function pick(song, scroll) {
  state.song = song;
  drawSong();
  if (scroll) document.getElementById("song-head").scrollIntoView({ behavior: "smooth", block: "start" });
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
  const select = document.getElementById("pick");
  const bySong = new Map();
  for (const song of [...state.data.songs].sort((a, b) => b.plays - a.plays || a.name.localeCompare(b.name))) {
    const opt = html("option", `${song.name} (${song.plays})`, select);
    opt.value = song.name;
    bySong.set(song.name, song);
  }
  select.onchange = () => pick(bySong.get(select.value), false);
  drawLeaders();
  pick(state.data.songs[0], false);
  const n = state.data.notes;
  document.getElementById("notes").textContent =
    `Version B follows every rule in the interface-design skill: targets at least 60 pixels (78 at the screen's edge), text at 16 pixels or your phone's text size, no value only on hover, and nothing wider than the screen. The content is the same as the original. ` +
    `From ${n.shows_with_setlist} shows with a setlist. The first song of a show is its opener whatever its set; any song in an encore set is an encore; ` +
    `otherwise the first and last songs of a set open and close it. ${n.segments.join(", ")} are left out, so a song just before Drums closes its set; soundcheck sets are skipped, and sets marked as a partial show have no slots ("no set label"). ` +
    `Years with fewer than ${n.min_plays} plays are left blank. Counts are observed.`;
}

main();
