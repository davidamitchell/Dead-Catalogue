// Repertoire view: songs by year, coloured by the share of the year's shows that played each.
// Reads data/repertoire.json, built by `python -m src.main site`.
"use strict";

const LABEL_W = 170;      // room for song names when rows are tall enough
const MIN_LABEL_ROW = 13; // row height at which names are drawn
const MAX_ROW = 18;
const PAGE = 60;          // rows drawn at once, each tall enough for its name
const ROW_H = 16;

const state = { data: null, sort: "first", find: "", rows: [], page: 0, selected: null, layout: null };

// The rows on the current page. All 440 rows at once would be under 2 pixels each, below the
// data-visualization skill's resolution check, so the heatmap pages through them instead.
function pageRows() {
  return state.rows.slice(state.page * PAGE, (state.page + 1) * PAGE);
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

function dark() {
  const t = document.documentElement.dataset.theme;
  return t === "dark" || (t !== "light" && matchMedia("(prefers-color-scheme: dark)").matches);
}

// One-hue sequential ramp (reference palette blue), light to dark on light surfaces,
// dark to light on dark surfaces. Share 0 draws nothing.
function ramp(share) {
  // Low end starts at a step that stays visible on the surface (palette ordinal floor).
  const [lo, hi] = dark() ? [[23, 87, 172], [182, 213, 248]] : [[132, 185, 243], [14, 61, 126]];
  const t = Math.sqrt(share); // spreads the many low shares
  const c = lo.map((v, i) => Math.round(v + (hi[i] - v) * t));
  return `rgb(${c[0]},${c[1]},${c[2]})`;
}

function sorted() {
  const songs = state.data.songs.filter((s) => s.name.toLowerCase().includes(state.find));
  const by = {
    first: (a, b) => a.first.localeCompare(b.first) || a.name.localeCompare(b.name),
    shows: (a, b) => b.shows - a.shows || a.name.localeCompare(b.name),
    rare: (a, b) => a.shows - b.shows || a.first.localeCompare(b.first) || a.name.localeCompare(b.name),
    // Most unlikely gap first: the chance of a gap this long if plays fell at random.
    gap: (a, b) => (a.gap ? a.gap[3] : 2) - (b.gap ? b.gap[3] : 2) || a.name.localeCompare(b.name),
  };
  return songs.sort(by[state.sort]);
}

function draw() {
  const canvas = document.getElementById("heat");
  const width = Math.max(260, canvas.parentElement.clientWidth);
  const rows = pageRows();
  const rowH = Math.min(MAX_ROW, ROW_H);
  const labels = rowH >= MIN_LABEL_ROW;
  const left = labels ? Math.min(LABEL_W, width * 0.4) : 0;
  const top = 22;
  const years = state.data.years;
  const colW = (width - left) / years.length;
  const height = top + rows.length * rowH + 4;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;
  const g = canvas.getContext("2d");
  g.scale(ratio, ratio);
  g.font = "12px system-ui, sans-serif";
  g.fillStyle = cssVar("--text-secondary");
  g.textBaseline = "middle";
  const step = [1, 2, 5, 10].find((k) => k * colW >= 34) || 10;
  years.forEach((y, j) => {
    if ((y - years[0]) % step === 0 && left + j * colW + 30 <= width) g.fillText(String(y), left + j * colW, 10);
  });
  const xOf = (date) => {
    const j = years.indexOf(+date.slice(0, 4));
    const day = (Date.UTC(+date.slice(0, 4), +date.slice(5, 7) - 1, +date.slice(8, 10)) - Date.UTC(+date.slice(0, 4), 0, 1)) / 864e5;
    return left + (j + day / 366) * colW;
  };
  const gap = rowH >= 4 ? 1 : 0;
  rows.forEach((song, i) => {
    const y0 = top + i * rowH;
    if (labels) {
      g.fillStyle = song === state.selected ? cssVar("--text-primary") : cssVar("--text-secondary");
      g.fillText(song.name.length > 24 ? song.name.slice(0, 23) + "…" : song.name, 0, y0 + rowH / 2);
    }
    song.per_year.forEach((n, j) => {
      if (!n) return;
      // A year with too few shows for its share to compare is drawn faint (small_year).
      g.globalAlpha = state.data.shows_per_year[j] < state.data.notes.small_year ? 0.35 : 1;
      g.fillStyle = ramp(n / state.data.shows_per_year[j]);
      g.fillRect(left + j * colW + 0.5, y0, Math.max(colW - 1, 0.5), Math.max(rowH - gap, 1));
    });
    g.globalAlpha = 1;
    // The longest absence, drawn where rows are tall enough to read it, and always on the selected row.
    if (song.gap && (rowH >= 4 || song === state.selected)) {
      g.strokeStyle = cssVar("--series-2");
      g.lineWidth = 2;
      g.beginPath();
      g.moveTo(xOf(song.gap[1]), y0 + rowH / 2);
      g.lineTo(xOf(song.gap[2]), y0 + rowH / 2);
      g.stroke();
    }
    // Bust-outs (W-0061 part 1): a dot ringed in the page colour, so it reads on any cell.
    if (rowH >= 4 || song === state.selected) {
      for (const d of song.back || []) {
        g.beginPath();
        g.arc(xOf(d), y0 + rowH / 2, Math.min(4, rowH / 2 - 0.5), 0, 2 * Math.PI);
        g.fillStyle = cssVar("--text-primary");
        g.fill();
        g.lineWidth = 1.5;
        g.strokeStyle = cssVar("--surface-1");
        g.stroke();
      }
    }
    if (song === state.selected) {
      g.strokeStyle = cssVar("--text-primary");
      g.lineWidth = 1;
      g.strokeRect(left + 0.5, y0 - 0.5, width - left - 1, Math.max(rowH, 2) + 1);
    }
  });
  state.layout = { left, top, rowH, colW };
}

function hit(evt) {
  const canvas = document.getElementById("heat");
  const box = canvas.getBoundingClientRect();
  const { left, top, rowH, colW } = state.layout;
  const x = evt.clientX - box.left, y = evt.clientY - box.top;
  const i = Math.floor((y - top) / rowH), j = Math.floor((x - left) / colW);
  const rows = pageRows();
  if (i < 0 || i >= rows.length) return null;
  return { song: rows[i], j: x < left ? -1 : j, x, y };
}

function showTip(evt) {
  const tip = document.getElementById("tip");
  const h = hit(evt);
  if (!h) { tip.style.display = "none"; return; }
  tip.replaceChildren();
  if (h.j >= 0 && h.j < state.data.years.length && h.song.per_year[h.j]) {
    const n = h.song.per_year[h.j], total = state.data.shows_per_year[h.j];
    html("strong", `${n} of ${total} shows`, tip);
    html("div", `${h.song.name}, ${state.data.years[h.j]}`, tip);
  } else {
    html("strong", h.song.name, tip);
  }
  html("div", `${h.song.shows} shows, ${h.song.first.slice(0, 4)} to ${h.song.last.slice(0, 4)}`, tip, "muted");
  const box = document.getElementById("heat").getBoundingClientRect();
  tip.style.left = `${Math.max(0, Math.min(h.x + 12, box.width - 260))}px`;
  tip.style.top = `${h.y + 12}px`;
  tip.style.display = "block";
}

function chance(p) {
  if (p >= 0.5) return "likely: this gap is what a song played this rarely would show";
  if (p < 1e-6) return "under 1 in a million";
  return `about 1 in ${Math.round(1 / p).toLocaleString()}`;
}

const gapShows = (s) => [showLink(s.gap[1]), " to ", showLink(s.gap[2])];

function choose(song) {
  state.selected = song;
  keepInAddress("song", song.name);
  render();
}

function drawDetail() {
  const box = document.getElementById("detail");
  box.replaceChildren();
  const s = state.selected;
  if (!s) return;
  html("h2", null, box).append(songLink(s.name));
  const facts = [
    ["First played", showLink(s.first)],
    ["Last played", showLink(s.last)],
    ["Shows", String(s.shows)],
    [measureLink("longest-absence", "Longest absence"), ...(s.gap ? [`${s.gap[0]} shows, `, ...gapShows(s)] : ["played once"])],
    [`Bust-outs (back after ${state.data.notes.bust_out_gap} or more shows without it)`, ...(s.back && s.back.length ? spaced(s.back.map((d) => showLink(d)), ", ") : ["none"])],
    [measureLink("absence-chance", "Chance of any gap that long if its plays fell at random (an upper limit)"), s.gap ? chance(s.gap[3]) : "not applicable"],
  ];
  const table = html("table", null, html("div", null, box, "scroll"));
  const body = html("tbody", null, table);
  for (const [k, ...v] of facts) {
    const tr = html("tr", null, body);
    html("th", null, tr).append(k);
    html("td", null, tr, "names").append(...v);
  }
}

// The top of the current order as text: the table view, and the touch and keyboard path.
const LIST_SIZE = 25;
const RARE_LIST_SIZE = 150;
function drawList() {
  const body = document.getElementById("list-rows");
  body.replaceChildren();
  const head = document.getElementById("list-head");
  const once = state.rows.filter((r) => r.shows === 1).length;
  head.textContent = state.rows.length
    ? state.sort === "rare"
      ? `Rarest first: ${once} songs played at exactly one show; first ${Math.min(RARE_LIST_SIZE, state.rows.length)} shown`
      : `Top ${Math.min(LIST_SIZE, state.rows.length)} in this order`
    : `No song matches "${state.find}"`;
  for (const s of state.rows.slice(0, state.sort === "rare" ? RARE_LIST_SIZE : LIST_SIZE)) {
    const tr = html("tr", null, body, s === state.selected ? "picked" : undefined);
    const a = hereLink(`?song=${encodeURIComponent(s.name)}`, s.name, () => {
      choose(s);
      document.getElementById("detail").scrollIntoView({ behavior: "smooth", block: "nearest" });
    });
    if (s === state.selected) a.setAttribute("aria-current", "true");
    html("td", null, tr).append(a);
    const years = [...new Set([s.first.slice(0, 4), s.last.slice(0, 4)])];
    html("td", null, tr, s.shows === 1 ? undefined : "names").append(...(s.shows === 1 ? [showLink(s.first)] : spaced(years.map(yearLink), " to ")));
    html("td", String(s.shows), tr, "num");
    html("td", null, tr, "names").append(...(s.gap ? gapShows(s) : ["played once"]));
    html("td", s.gap ? chance(s.gap[3]) : "", tr);
  }
}

function drawLegend() {
  const box = document.getElementById("legend");
  box.replaceChildren();
  html("span", "Share of the year's shows: ", box);
  for (const share of [0.05, 0.25, 0.5, 0.75, 1]) {
    const sw = html("span", null, box);
    sw.style.cssText = `display:inline-block;width:18px;height:10px;margin:0 2px 0 8px;border-radius:2px;background:${ramp(share)}`;
    html("span", `${Math.round(share * 100)}%`, box);
  }
  const key = html("span", null, box);
  key.style.cssText = "display:inline-block;width:18px;height:2px;margin:0 4px 3px 16px;background:var(--series-2)";
  html("span", "longest absence", box);
  const dot = html("span", null, box);
  dot.style.cssText = "display:inline-block;width:9px;height:9px;margin:0 4px 0 16px;border-radius:50%;background:var(--text-primary);box-shadow:0 0 0 1.5px var(--surface-1)";
  html("span", `bust-out (back after ${state.data.notes.bust_out_gap}+ shows)`, box);
}

function drawNotes() {
  const n = state.data.notes;
  document.getElementById("notes").textContent =
    `${state.rows.length} of ${state.data.songs.length} songs shown, from ${n.shows_with_setlist} shows with a setlist. ` +
    `A song played twice in one show counts once; years with fewer than ${n.small_year} shows are drawn faint, since a share of so few shows does not compare. ${n.segments.join(", ")} are segments, not songs, and are left out; ` +
    `${n.unmatched_rows} setlist rows with an unmatched song name are not counted. A gap counts shows with a setlist, so a gap can also be a hole in the data, ` +
    `and a song name the sources got wrong can make a false gap. The absence ranking compares each gap with plays falling at random among the shows since the song's debut; real eras are not random, and the chance shown is an upper limit (a union bound), so a high rank is a conjecture to check, not a finding.`;
}

function drawPager() {
  const pages = Math.max(1, Math.ceil(state.rows.length / PAGE));
  state.page = Math.min(state.page, pages - 1);
  const first = state.rows.length ? state.page * PAGE + 1 : 0, last = Math.min(state.rows.length, (state.page + 1) * PAGE);
  document.getElementById("page-label").textContent = `Songs ${first} to ${last} of ${state.rows.length}`;
  const range = (p) => (p < 0 || p >= pages ? "None" : `${p * PAGE + 1} to ${Math.min(state.rows.length, (p + 1) * PAGE)}`);
  for (const [id, p] of [["page-prev", state.page - 1], ["page-next", state.page + 1]]) {
    const b = document.getElementById(id);
    b.disabled = range(p) === "None";
    b.lastElementChild.textContent = range(p);
  }
}

function render() {
  state.rows = sorted();
  drawPager();
  if (!state.rows.includes(state.selected)) state.selected = null;
  for (const b of document.querySelectorAll("[data-sort]")) b.setAttribute("aria-pressed", String(b.dataset.sort === state.sort));
  draw();
  drawLegend();
  drawDetail();
  drawList();
  drawNotes();
}

async function main() {
  try {
    const res = await fetch("data/repertoire.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  for (const b of document.querySelectorAll("[data-sort]")) b.onclick = () => { state.sort = b.dataset.sort; state.page = 0; render(); };
  document.getElementById("page-prev").onclick = () => { state.page -= 1; render(); };
  document.getElementById("page-next").onclick = () => { state.page += 1; render(); };
  const find = document.getElementById("find");
  find.oninput = () => { state.find = find.value.trim().toLowerCase(); state.page = 0; render(); };
  // Enter picks the first match, so the detail is reachable from the keyboard.
  find.onkeydown = (e) => { if (e.key === "Enter" && state.find && state.rows.length) choose(state.rows[0]); };
  const canvas = document.getElementById("heat");
  canvas.onpointermove = showTip;
  canvas.onpointerleave = () => { document.getElementById("tip").style.display = "none"; };
  canvas.onclick = (evt) => {
    const h = hit(evt);
    if (h) { choose(h.song); document.getElementById("detail").scrollIntoView({ behavior: "smooth", block: "nearest" }); }
  };
  const asked = state.data.songs.find((s) => s.name === askedFor("song"));
  if (asked) {
    // Open at the song: its page of the chart in the first order, and its figures.
    state.page = Math.floor(sorted().indexOf(asked) / PAGE);
    choose(asked);
    document.getElementById("detail").scrollIntoView({ block: "nearest" });
  } else render();
  let pending = null;
  window.addEventListener("resize", () => { clearTimeout(pending); pending = setTimeout(draw, 150); });
  // The canvas bakes colours in, so redraw when the theme changes.
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", render);
  new MutationObserver(render).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
}

main();
