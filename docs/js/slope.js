// Rise and fall (W-0104): a slope chart of the songs in the top N of either of two years, from
// their value in the first year to their value in the second. Share of shows or shows played,
// by a setting; both years and the setting are kept in the address. Reads data/repertoire.json.
"use strict";

(() => {
  const NS = "http://www.w3.org/2000/svg";
  const N = 6; // 10, 8 and 6 were rendered at 320px; 6 keeps labels near their points
  const GAP = 20; // least vertical distance between two labels, in px
  const svgEl = (name, attrs, parent) => {
    const n = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    parent.appendChild(n);
    return n;
  };

  // Push labels apart so no two are closer than GAP, keeping their order.
  function dodge(ys, lo, hi) {
    const order = ys.map((y, i) => [y, i]).sort((a, b) => a[0] - b[0]);
    const out = ys.slice();
    let last = -Infinity;
    for (const [y, i] of order) { out[i] = Math.max(y, last + GAP); last = out[i]; }
    const over = last - hi;
    if (over > 0) for (const [, i] of order) out[i] = Math.max(lo, out[i] - over);
    let prev = -Infinity;
    for (const [, i] of order) { out[i] = Math.max(out[i], prev + GAP); prev = out[i]; }
    return out;
  }

  function draw(data, a, b, unit) {
    const ia = data.years.indexOf(a), ib = data.years.indexOf(b);
    const val = (s, i) => (unit === "share" ? s.per_year[i] / data.shows_per_year[i] : s.per_year[i]);
    const top = (i) => new Set([...data.songs].sort((x, y) => y.per_year[i] - x.per_year[i] || x.name.localeCompare(y.name)).slice(0, N));
    const songs = [...new Set([...top(ia), ...top(ib)])];
    const fmt = (v) => (unit === "share" ? `${Math.round(100 * v)}%` : String(v));
    document.getElementById("sl-sub").textContent =
      `${unit === "share" ? "Share of the year's shows that played the song (%)" : "Shows that played the song (count)"}, ${a} and ${b}; the top ${N} songs of either year (${songs.length} songs)`;

    const svg = document.getElementById("sl-chart");
    svg.replaceChildren();
    const W = Math.max(300, Math.round(svg.parentElement.clientWidth || 300));
    const H = Math.max(260, songs.length * GAP + 60);
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const xa = 56, xb = Math.round(W * 0.38);
    const T = 34, B = H - 14;
    const max = Math.max(...songs.flatMap((s) => [val(s, ia), val(s, ib)])) || 1;
    const y = (v) => B - (v / max) * (B - T);
    const axis = svgEl("g", { class: "axis sl" }, svg);
    svgEl("text", { x: xa, y: 18, "text-anchor": "middle", "font-weight": 600 }, axis).textContent = a;
    svgEl("text", { x: xb, y: 18, "text-anchor": "middle", "font-weight": 600 }, axis).textContent = b;
    svgEl("line", { x1: xa, x2: xa, y1: T, y2: B, stroke: "var(--rule)" }, svg);
    svgEl("line", { x1: xb, x2: xb, y1: T, y2: B, stroke: "var(--rule)" }, svg);
    const ly = dodge(songs.map((s) => y(val(s, ia))), T, B);
    const ry = dodge(songs.map((s) => y(val(s, ib))), T, B);
    songs.forEach((s, k) => {
      const va = val(s, ia), vb = val(s, ib);
      const colour = vb > va ? "var(--series-1)" : vb < va ? "var(--series-2)" : "var(--text-secondary)";
      svgEl("line", { x1: xa, y1: y(va), x2: xb, y2: y(vb), stroke: colour, "stroke-width": 2.5 }, svg);
      for (const [x, v] of [[xa, va], [xb, vb]]) svgEl("circle", { cx: x, cy: y(v), r: 4, fill: colour }, svg);
      // A label moved off its point keeps a thin leader to it.
      if (Math.abs(ly[k] - y(va)) > 2) svgEl("line", { x1: xa - 6, y1: ly[k], x2: xa, y2: y(va), stroke: "var(--text-secondary)" }, svg);
      if (Math.abs(ry[k] - y(vb)) > 2) svgEl("line", { x1: xb, y1: y(vb), x2: xb + 6, y2: ry[k], stroke: "var(--text-secondary)" }, svg);
      svgEl("text", { x: xa - 8, y: ly[k] + 5, "text-anchor": "end" }, axis).textContent = fmt(va);
      svgEl("text", { x: xb + 10, y: ry[k] + 5 }, axis).textContent = `${fmt(vb)} ${s.name}`;
    });
    const right = Math.max(...[...axis.querySelectorAll("text")].map((t) => t.getBBox().x + t.getBBox().width)) + 8;
    if (right > W) { svg.setAttribute("viewBox", `0 0 ${Math.ceil(right)} ${H}`); svg.style.width = `${Math.ceil(right)}px`; } else svg.style.width = "";
    svg.setAttribute("aria-label", `Slope chart of ${songs.length} songs from ${a} to ${b}`);
    return { songs: songs.length, H };
  }

  async function main() {
    const res = await fetch("data/repertoire.json");
    if (!res.ok) return;
    const data = await res.json();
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
