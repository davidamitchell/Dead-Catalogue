// Rise and fall (W-0104): the songs in the top N of either of two years (ties at Nth included,
// never-played songs left out), one row each, sorted by change: a hollow dot at the first year's
// value, an arrow to the second year's. Share of shows or shows played, by a setting; both years
// and the setting are kept in the address. Reads data/repertoire.json.
// A slope chart was tried first: at 320px its end labels could not be matched to their lines
// (review, 2026-12-22), so each song gets its own row instead.
"use strict";

(() => {
  const NS = "http://www.w3.org/2000/svg";
  const N = 6;
  const svgEl = (name, attrs, parent) => {
    const n = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    parent.appendChild(n);
    return n;
  };
  const html = (tag, text, parent, cls) => {
    const n = document.createElement(tag);
    if (text !== undefined && text !== null) n.textContent = text;
    if (cls) n.className = cls;
    parent.appendChild(n);
    return n;
  };

  function top(data, i) {
    const played = data.songs.filter((s) => s.per_year[i] > 0).sort((x, y) => y.per_year[i] - x.per_year[i]);
    if (played.length <= N) return played;
    const cut = played[N - 1].per_year[i];
    return played.filter((s) => s.per_year[i] >= cut);
  }

  function draw(data, a, b, unit) {
    const ia = data.years.indexOf(a), ib = data.years.indexOf(b);
    const val = (s, i) => (unit === "share" ? s.per_year[i] / data.shows_per_year[i] : s.per_year[i]);
    const fmt = (v) => (unit === "share" ? `${Math.round(100 * v)}%` : String(v));
    const songs = [...new Set([...top(data, ia), ...top(data, ib)])]
      .sort((x, y) => (val(y, ib) - val(y, ia)) - (val(x, ib) - val(x, ia)) || x.name.localeCompare(y.name));
    document.getElementById("sl-sub").textContent =
      `${unit === "share" ? "Share of the year's shows that played the song (%)" : "Shows that played the song (count)"}, ${a} (hollow dot) to ${b} (arrow); the top ${N} songs of either year, ties included (${songs.length} songs), biggest rise first`;
    const max = Math.max(...songs.flatMap((s) => [val(s, ia), val(s, ib)])) || 1;
    const box = document.getElementById("sl-rows");
    box.replaceChildren();
    for (const s of songs) {
      const va = val(s, ia), vb = val(s, ib);
      const colour = vb > va ? "var(--series-1)" : vb < va ? "var(--series-2)" : "var(--text-secondary)";
      const li = html("li", null, box);
      const head = html("div", null, li, "sl-head");
      html("span", null, head).append(songLink(s.name));
      html("span", `${fmt(va)} to ${fmt(vb)}`, head, "count");
      const W = Math.max(280, Math.round(box.clientWidth || 300)), H = 24, L = 8, R = 12;
      const x = (v) => L + (v / max) * (W - L - R);
      const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": `${s.name}: ${fmt(va)} in ${a}, ${fmt(vb)} in ${b}` }, li);
      svgEl("line", { x1: L, x2: W - R, y1: H / 2, y2: H / 2, stroke: "var(--rule)" }, svg);
      svgEl("line", { x1: x(va), x2: x(vb), y1: H / 2, y2: H / 2, stroke: colour, "stroke-width": 3 }, svg);
      if (vb !== va) {
        const d = vb > va ? -1 : 1;
        svgEl("path", { d: `M${x(vb)},${H / 2} l${d * 8},-6 l0,12 z`, fill: colour }, svg);
      }
      svgEl("circle", { cx: x(va), cy: H / 2, r: 5, fill: "var(--surface-1)", stroke: colour, "stroke-width": 2.5 }, svg);
    }
  }

  async function main() {
    const res = await fetch("data/repertoire.json");
    if (!res.ok) return;
    const data = await res.json();
    await linksReady;
    const q = new URL(location.href).searchParams;
    const years = data.years;
    const pick = (v, d) => (years.includes(+v) ? +v : d);
    const state = { a: pick(q.get("from"), 1976), b: pick(q.get("to"), 1977), unit: q.get("as") === "plays" ? "plays" : "share" };
    const sa = document.getElementById("sl-a"), sb = document.getElementById("sl-b");
    for (const s of [sa, sb]) for (const y of years) { const o = document.createElement("option"); o.value = o.textContent = y; s.appendChild(o); }
    const sync = () => {
      sa.value = state.a; sb.value = state.b;
      for (const btn of document.querySelectorAll("#sl-unit button")) btn.setAttribute("aria-pressed", String(btn.dataset.v === state.unit));
      const url = new URL(location.href);
      url.searchParams.set("from", state.a); url.searchParams.set("to", state.b);
      if (state.unit === "plays") url.searchParams.set("as", "plays"); else url.searchParams.delete("as");
      history.replaceState(null, "", url);
      draw(data, state.a, state.b, state.unit);
    };
    sa.onchange = () => { state.a = +sa.value; sync(); };
    sb.onchange = () => { state.b = +sb.value; sync(); };
    for (const btn of document.querySelectorAll("#sl-unit button")) btn.onclick = () => { state.unit = btn.dataset.v; sync(); };
    sync();
    window.addEventListener("resize", () => draw(data, state.a, state.b, state.unit));
  }
  main();
})();
