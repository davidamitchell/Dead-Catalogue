// Top 10 by rank, year by year (W-0083, a trial the owner asked for "just to see what it looks
// like"; remove this file and its section in across.html to take it out). Each year's songs are
// ranked by shows played, ties sharing a rank, and a song's line is drawn only while it is in
// the top 10. Reads data/repertoire.json, built by `python -m src.main site`.
"use strict";

(() => {
  const NS = "http://www.w3.org/2000/svg";
  const TOP = 10;
  const make = (name, attrs, parent) => {
    const n = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    parent.appendChild(n);
    return n;
  };
  const rb = { data: null, ranks: null, song: null };

  // Competition ranks per year: 1, 2, 2, 4. Only songs ranked TOP or better are kept.
  function rank() {
    const { years, songs } = rb.data;
    const out = new Map();
    years.forEach((_, j) => {
      const played = songs.filter((s) => s.per_year[j] > 0).sort((a, b) => b.per_year[j] - a.per_year[j]);
      let r = 0;
      played.forEach((s, k) => {
        if (k === 0 || s.per_year[j] < played[k - 1].per_year[j]) r = k + 1;
        if (r > TOP) return;
        if (!out.has(s)) out.set(s, new Array(years.length).fill(null));
        out.get(s)[j] = r;
      });
    });
    return out;
  }

  function draw() {
    const { years, shows_per_year: perYear, notes } = rb.data;
    const svg = document.getElementById("rank-chart");
    const W = Math.max(280, Math.round(svg.parentElement.clientWidth));
    const left = 28, top = 8, bottom = 28, rowH = 28, H = top + (TOP - 1) * rowH + bottom;
    const x = (j) => left + 6 + (j / (years.length - 1)) * (W - left - 12);
    const y = (r) => top + (r - 1) * rowH;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    svg.setAttribute("width", W);
    svg.setAttribute("height", H);
    svg.replaceChildren();
    for (const r of [1, 5, 10]) {
      make("text", { x: 0, y: y(r) + 6, "font-size": 16, fill: "var(--text-secondary)" }, svg).textContent = String(r);
    }
    years.forEach((yr, j) => {
      // A year with too few shows is shaded: its ranks rest on a handful of shows.
      if (perYear[j] < notes.small_year) make("rect", { x: x(j) - 4, y: top - 6, width: 8, height: (TOP - 1) * rowH + 12, fill: "var(--grid)" }, svg);
      if ((yr - years[0]) % 10 === 0 || j === years.length - 1) {
        make("text", { x: x(j), y: H - 4, "font-size": 16, fill: "var(--text-secondary)", "text-anchor": j === years.length - 1 ? "end" : "middle" }, svg).textContent = String(yr);
      }
    });
    const line = (ranks, attrs) => {
      let d = "";
      ranks.forEach((r, j) => {
        if (r === null) return;
        d += `${j > 0 && ranks[j - 1] !== null ? "L" : "M"}${x(j).toFixed(1)},${y(r).toFixed(1)}`;
      });
      return make("path", { d, fill: "none", ...attrs }, svg);
    };
    for (const [s, ranks] of rb.ranks) if (s !== rb.song) line(ranks, { stroke: "var(--text-secondary)", "stroke-width": 1 });
    const mine = rb.ranks.get(rb.song);
    line(mine, { stroke: "var(--series-1)", "stroke-width": 4 });
    mine.forEach((r, j) => { if (r !== null) make("circle", { cx: x(j), cy: y(r), r: 4, fill: "var(--series-1)" }, svg); });
    svg.setAttribute("aria-label", `Each year's top ${TOP} songs by rank, ${years[0]} to ${years[years.length - 1]}, with ${rb.song.name} drawn in blue`);
    const inTop = mine.map((r, j) => [years[j], r]).filter(([, r]) => r !== null);
    document.getElementById("rank-sub").textContent = `Rank among each year's songs by shows played, top ${TOP} (ties share a rank), ${years[0]} to ${years[years.length - 1]}; shaded years have under ${notes.small_year} shows`;
    document.getElementById("rank-text").textContent = inTop.length
      ? `${rb.song.name}, rank by year: ${inTop.map(([yr, r]) => `${yr} ${r}`).join(", ")}`
      : `${rb.song.name} was never in a year's top ${TOP}.`;
    // A tap picks the song nearest the finger: the year under it, then the closest rank.
    svg.onclick = (evt) => {
      const box = svg.getBoundingClientRect();
      const sx = ((evt.clientX - box.left) / box.width) * W, sy = ((evt.clientY - box.top) / box.height) * H;
      const j = Math.round(((sx - left - 6) / (W - left - 12)) * (years.length - 1));
      if (j < 0 || j >= years.length) return;
      let best = null;
      for (const [s, ranks] of rb.ranks) {
        if (ranks[j] === null) continue;
        const dist = Math.abs(y(ranks[j]) - sy);
        if (!best || dist < best[0]) best = [dist, s];
      }
      if (best) choose(best[1]);
    };
  }

  function choose(song) {
    rb.song = song;
    document.getElementById("rank-song").value = song.name;
    const url = new URL(location.href);
    url.searchParams.set("rank", song.name);
    history.replaceState(null, "", url);
    draw();
  }

  async function main() {
    try {
      const res = await fetch("data/repertoire.json");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      rb.data = await res.json();
    } catch (err) {
      document.getElementById("rank-text").textContent = `The data file did not load (${err.message}).`;
      return;
    }
    rb.ranks = rank();
    const years = (s) => rb.ranks.get(s).filter((r) => r !== null).length;
    const listed = [...rb.ranks.keys()].sort((a, b) => years(b) - years(a) || a.name.localeCompare(b.name));
    const sel = document.getElementById("rank-song");
    for (const s of listed) {
      const o = document.createElement("option");
      o.value = s.name;
      o.textContent = `${s.name} (${years(s)} ${years(s) === 1 ? "year" : "years"})`;
      sel.appendChild(o);
    }
    const asked = new URL(location.href).searchParams.get("rank");
    rb.song = listed.find((s) => s.name === asked) || listed[0];
    sel.value = rb.song.name;
    sel.onchange = () => choose(listed.find((s) => s.name === sel.value));
    draw();
    let width = window.innerWidth;
    window.addEventListener("resize", () => { if (window.innerWidth !== width) { width = window.innerWidth; draw(); } });
  }

  main();
})();
