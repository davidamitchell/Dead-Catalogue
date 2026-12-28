// In and out (W-0103): per year or decade, the songs that debuted, the songs played for the last
// time and the songs played, as counts or as shares of the songs played in that period. The data
// ends in 1995, so no last play is counted there. Reads data/repertoire.json.
"use strict";

(() => {
  const NS = "http://www.w3.org/2000/svg";
  const svgEl = (name, attrs, parent) => {
    const n = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    parent.appendChild(n);
    return n;
  };
  const cell = (tr, text, cls) => { const td = document.createElement("td"); td.textContent = text; if (cls) td.className = cls; tr.appendChild(td); };

  function periods(data, per) {
    const years = data.years, end = years[years.length - 1];
    const keyOf = (y) => (per === "decade" ? Math.floor(y / 10) * 10 : y);
    const out = new Map();
    for (const y of years) if (!out.has(keyOf(y))) out.set(keyOf(y), { key: keyOf(y), from: y, to: y, debut: 0, last: 0, played: 0 });
    for (const p of out.values()) p.to = Math.max(...years.filter((y) => keyOf(y) === p.key));
    for (const s of data.songs) {
      const first = +s.first.slice(0, 4), last = +s.last.slice(0, 4);
      out.get(keyOf(first)).debut += 1;
      if (last !== end) out.get(keyOf(last)).last += 1;
      const seen = new Set();
      s.per_year.forEach((n, i) => { if (n > 0) seen.add(keyOf(years[i])); });
      for (const k of seen) out.get(k).played += 1;
    }
    for (const p of out.values()) p.ends = p.to === end; // the period holding the data's last year
    return [...out.values()];
  }

  function draw(data, unit, per) {
    const rows = periods(data, per);
    const end = data.years[data.years.length - 1];
    const val = (p, n) => (unit === "share" ? (p.played ? n / p.played : 0) : n);
    const fmt = (p, n) => (unit === "share" ? `${Math.round(100 * val(p, n))}%` : String(n));
    const label = (p) => (per === "decade" ? `${p.from}–${String(p.to).slice(2)}` : String(p.key));
    document.getElementById("io-sub").textContent =
      `Songs debuted and played for the last time, ${unit === "share" ? "as a share of the songs played" : "count"}, by ${per}, ${data.years[0]} to ${end}; no last plays counted in ${end}, where the data ends`;
    document.getElementById("io-period").textContent = per === "decade" ? "Decade" : "Year";

    const svg = document.getElementById("io-chart");
    svg.replaceChildren();
    const W = Math.max(300, Math.round(svg.parentElement.clientWidth || 300)), H = 220;
    const M = { top: 12, right: 8, bottom: 30, left: 52 };
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const top = Math.max(...rows.map((p) => Math.max(val(p, p.debut), val(p, p.last)))) || 1;
    const mid = M.top + (H - M.top - M.bottom) / 2;
    const half = (H - M.top - M.bottom) / 2;
    const band = (W - M.left - M.right) / rows.length;
    const bw = Math.max(2, band * 0.7);
    const axis = svgEl("g", { class: "axis" }, svg);
    for (const [v, yy] of [[top, M.top], [0, mid], [top, mid + half]]) {
      svgEl("line", { x1: M.left, x2: W - M.right, y1: yy, y2: yy, stroke: "var(--rule)" }, svg);
      svgEl("text", { x: M.left - 6, y: yy + 4, "text-anchor": "end" }, axis).textContent = unit === "share" ? `${Math.round(100 * v)}%` : Math.round(v);
    }
    rows.forEach((p, i) => {
      const x = M.left + i * band + (band - bw) / 2;
      const up = (val(p, p.debut) / top) * half;
      svgEl("rect", { x, y: mid - up, width: bw, height: Math.max(up, 0.5), fill: "var(--series-1)" }, svg);
      if (!(p.ends && per === "year")) {
        const down = (val(p, p.last) / top) * half;
        svgEl("rect", { x, y: mid, width: bw, height: Math.max(down, 0.5), fill: "var(--series-2)" }, svg);
      }
      const tick = per === "decade" || p.key % 10 === 0;
      if (tick) svgEl("text", { x: x + bw / 2, y: H - 6, "text-anchor": "middle" }, axis).textContent = per === "decade" ? label(p) : p.key;
    });
    if (per === "year") svgEl("text", { x: W - M.right, y: mid + half - 6, "text-anchor": "end" }, axis).textContent = "1995: data ends";
    svg.setAttribute("aria-label", `Songs debuted and last played by ${per}`);

    // Songs played in each period, on its own axis: the base the shares are taken from.
    document.getElementById("io-played-sub").textContent = `Songs played (count), by ${per}`;
    const ps = document.getElementById("io-played");
    ps.replaceChildren();
    const PH = 160, PM = { top: 12, right: 8, bottom: 30, left: 52 };
    ps.setAttribute("viewBox", `0 0 ${W} ${PH}`);
    const pmax = Math.max(...rows.map((p) => p.played)) || 1;
    const py = (v) => PH - PM.bottom - (v / pmax) * (PH - PM.top - PM.bottom);
    const px = (i) => PM.left + i * band + band / 2;
    const pa = svgEl("g", { class: "axis" }, ps);
    for (const v of [0, pmax]) {
      svgEl("line", { x1: PM.left, x2: W - PM.right, y1: py(v), y2: py(v), stroke: "var(--rule)" }, ps);
      svgEl("text", { x: PM.left - 6, y: py(v) + 5, "text-anchor": "end" }, pa).textContent = v;
    }
    svgEl("path", { d: rows.map((p, i) => `${i ? "L" : "M"}${px(i).toFixed(1)},${py(p.played).toFixed(1)}`).join(""), fill: "none", stroke: "var(--text-primary)", "stroke-width": 2 }, ps);
    rows.forEach((p, i) => {
      svgEl("circle", { cx: px(i), cy: py(p.played), r: 4, fill: "var(--text-primary)" }, ps);
      if (per === "decade" || p.key % 10 === 0) svgEl("text", { x: px(i), y: PH - 6, "text-anchor": "middle" }, pa).textContent = label(p);
    });
    ps.setAttribute("aria-label", `Songs played by ${per}`);

    const body = document.getElementById("io-rows");
    body.replaceChildren();
    for (const p of rows) {
      const tr = document.createElement("tr");
      if (per === "year") { const td = document.createElement("td"); td.append(yearLink(p.key)); tr.appendChild(td); } else cell(tr, label(p));
      cell(tr, fmt(p, p.debut), "num");
      cell(tr, p.ends && per === "year" ? "data ends" : fmt(p, p.last) + (p.ends ? ` (to ${end - 1})` : ""), "num");
      cell(tr, String(p.played), "num");
      body.appendChild(tr);
    }
  }

  async function main() {
    const res = await fetch("data/repertoire.json");
    if (!res.ok) return;
    const data = await res.json();
    await linksReady;
    const q = new URL(location.href).searchParams;
    const state = { unit: q.get("io") === "share" ? "share" : "count", per: q.get("per") === "decade" ? "decade" : "year" };
    const sync = () => {
      for (const [id, key] of [["io-unit", "unit"], ["io-per", "per"]]) {
        for (const b of document.querySelectorAll(`#${id} button`)) b.setAttribute("aria-pressed", String(b.dataset.v === state[key]));
      }
      const url = new URL(location.href);
      if (state.unit === "share") url.searchParams.set("io", "share"); else url.searchParams.delete("io");
      if (state.per === "decade") url.searchParams.set("per", "decade"); else url.searchParams.delete("per");
      history.replaceState(null, "", url);
      draw(data, state.unit, state.per);
    };
    for (const [id, key] of [["io-unit", "unit"], ["io-per", "per"]]) {
      for (const b of document.querySelectorAll(`#${id} button`)) b.onclick = () => { state[key] = b.dataset.v; sync(); };
    }
    sync();
    window.addEventListener("resize", () => draw(data, state.unit, state.per));
  }
  main();
})();
