// Top 10 by rank, year by year (W-0083, a trial the owner asked for "just to see what it looks
// like"; remove this file and its section in across.html to take it out). Each year's songs are
// ranked by shows played, ties sharing a rank, and drawn as a grid: a row per year, the top 10
// in rank order across it. Reads data/repertoire.json, built by `python -m src.main site`.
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

  // One row per year; the year's top 10 songs in rank order across it. Tied songs sit side by
  // side in one rank group and groups are split by a gap, so a tie never hides a song.
  function rows() {
    const { years, songs } = rb.data;
    return years.map((_, j) => {
      const here = [...rb.ranks].filter(([, r]) => r[j] !== null).map(([s, r]) => [s, r[j]]);
      here.sort((x, y) => x[1] - y[1] || y[0].per_year[j] - x[0].per_year[j] || x[0].name.localeCompare(y[0].name));
      return here;
    });
  }

  function draw() {
    const { years, shows_per_year: perYear, notes } = rb.data;
    const svg = document.getElementById("rank-chart");
    const grid = rows();
    const W = Math.max(280, Math.round(svg.parentElement.clientWidth));
    const left = 62, rowH = 22, gap = 4;
    const groups = (row) => new Set(row.map(([, r]) => r)).size;
    // The largest square that fits every row: its squares plus the fixed gaps between groups.
    const cell = Math.min(22, ...grid.map((row) => (W - left - (groups(row) - 1) * gap) / row.length));
    const H = years.length * rowH;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    svg.setAttribute("width", W);
    svg.setAttribute("height", H);
    svg.replaceChildren();
    rb.cells = [];
    grid.forEach((row, j) => {
      const y0 = j * rowH;
      const thin = perYear[j] < notes.small_year;
      make("text", { x: 0, y: y0 + rowH / 2 + 6, "font-size": 16, fill: "var(--text-secondary)" }, svg).textContent = `${years[j]}${thin ? "*" : ""}`;
      let x = left, prev = null;
      for (const [s, r] of row) {
        if (prev !== null && r !== prev) x += gap;
        const on = s === rb.song;
        make("rect", {
          x: x + 1, y: y0 + 3, width: Math.max(cell - 2, 2), height: rowH - 6, rx: 2,
          fill: on ? "var(--series-1)" : "none", stroke: on ? "var(--series-1)" : "var(--text-secondary)", "stroke-width": 1,
        }, svg);
        rb.cells.push({ x, y: y0, w: cell, h: rowH, song: s, year: years[j], rank: r, tied: row.filter(([, q]) => q === r).length, shows: s.per_year[j] });
        x += cell;
        prev = r;
      }
    });
    rb.layout = { W, H };
    svg.setAttribute("aria-label", `Each year's top ${TOP} songs in rank order, ${years[0]} to ${years[years.length - 1]}, with ${rb.song.name} filled`);
    const mine = rb.ranks.get(rb.song);
    const inTop = mine.map((r, j) => [years[j], r]).filter(([, r]) => r !== null);
    document.getElementById("rank-sub").textContent = `Each year's top ${TOP} songs by shows played, rank 1 at the left (ties side by side), ${years[0]} to ${years[years.length - 1]}; * under ${notes.small_year} shows`;
    document.getElementById("rank-text").replaceChildren(songLink(rb.song.name), ...(inTop.length
      ? [", rank by year: ", ...inTop.flatMap(([yr, r], i) => [yearLink(yr), ` ${r}${i < inTop.length - 1 ? ", " : ""}`])]
      : [` was never in a year's top ${TOP}.`]));
  }

  // The square under the finger, or null.
  function hit(evt) {
    const svg = document.getElementById("rank-chart");
    const box = svg.getBoundingClientRect();
    const sx = ((evt.clientX - box.left) / box.width) * rb.layout.W, sy = ((evt.clientY - box.top) / box.height) * rb.layout.H;
    return rb.cells.find((c) => sx >= c.x && sx < c.x + c.w && sy >= c.y && sy < c.y + c.h) || null;
  }

  function describe(c) {
    return `${c.year}: ${c.song.name}, rank ${c.rank}${c.tied > 1 ? ` (tied with ${c.tied - 1} more)` : ""}, ${c.shows} shows`;
  }

  // Press and hold, then drag, reads each square in a bar away from the finger; lifting (or a
  // tap) lights that song up in every year.
  function wire() {
    const svg = document.getElementById("rank-chart");
    const readout = document.getElementById("rank-readout");
    holdToRead(svg, {
      move: (evt) => {
        const c = hit(evt);
        if (!c) return;
        readout.textContent = describe(c);
        readout.className = `rank-readout ${evt.clientY < window.innerHeight / 2 ? "bottom" : "top"}`;
        readout.style.display = "block";
      },
      lift: (evt) => { readout.style.display = "none"; const c = hit(evt); if (c) choose(c.song); },
      cancel: () => { readout.style.display = "none"; },
    });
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
      await linksReady;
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
    wire();
    let width = window.innerWidth;
    window.addEventListener("resize", () => { if (window.innerWidth !== width) { width = window.innerWidth; draw(); } });
  }

  main();
})();
