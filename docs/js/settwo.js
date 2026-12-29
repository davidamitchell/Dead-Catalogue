// Set two: the commonest songs at each step of a second set, by decade.
// Reads data/settwo.json, built by `python -m src.main site`.
"use strict";

const TITLES = { opener: "Opened the set", into: "Led into Drums or Space", out: "Came out of them", closer: "Closed the set" };
const state = { data: null, decade: null };

function html(tag, text, parent, cls) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (cls) node.className = cls;
  if (parent) parent.appendChild(node);
  return node;
}

function median(xs) {
  return xs.length ? xs[Math.floor((xs.length - 1) / 2)] : 0;
}

function draw() {
  const d = state.data.decades[state.decade];
  const box = document.getElementById("decades");
  box.replaceChildren();
  for (const k of Object.keys(state.data.decades)) {
    const b = html("button", k, box);
    b.type = "button";
    b.setAttribute("aria-pressed", String(k === state.decade));
    b.onclick = () => { state.decade = k; draw(); };
  }
  const share = Math.round((d.with_drums / d.sets) * 100);
  document.getElementById("summary").textContent =
    `${d.sets} second sets; ${d.with_drums} (${share}%) had Drums or Space. ` +
    (d.with_drums ? `Typically ${median(d.before)} songs before them and ${median(d.after)} after.` : "");
  document.getElementById("flow-sub").textContent = `Share of second sets with each song at each step (%; around Drums and Space, of the sets that had them), ${state.decade}`;
  const flow = document.getElementById("flow");
  flow.replaceChildren();
  state.data.stages.forEach((stage, i) => {
    const col = html("section", null, flow, "flow-step");
    html("h2", TITLES[stage], col);
    const base = stage === "into" || stage === "out" ? d.with_drums : d.sets;
    const rows = d.top[stage];
    if (!rows.length) html("p", "None in this decade.", col, "muted");
    const table = html("table", null, html("div", null, col, "scroll"));
    const body = html("tbody", null, table);
    const max = Math.max(1, ...rows.map((r) => r[1]));
    for (const [name, n] of rows) {
      const tr = html("tr", null, body);
      html("td", null, tr).append(songLink(name));
      html("td", `${Math.round((n / base) * 100)}%`, tr, "num");
      html("span", null, html("td", null, tr, "barcell"), "bar").style.width = `${Math.round((n / max) * 100)}%`;
    }
    if (i < state.data.stages.length - 1) html("div", "→", flow, "flow-arrow").setAttribute("aria-hidden", "true");
  });
}

async function main() {
  try {
    const res = await fetch("data/settwo.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    state.data = await res.json();
    await linksReady;
  } catch (err) {
    document.getElementById("notes").textContent =
      `The data file did not load (${err.message}). Build it with: python -m src.main site`;
    return;
  }
  state.decade = "1980s";
  draw();
  document.getElementById("notes").textContent =
    "A second set is a set labelled as the second (Set 2, Electric Set 2 and the like), not a partial one. Shares for opener and closer are of all second sets; " +
    "for the songs around Drums and Space, of the sets that had them. Before 1980 fewer second sets list Drums or Space; the data cannot tell a segment that was not written down from one that was not played. A set that opens with Drums has no song into it, so the into column can count fewer sets than had Drums or Space.";
}

main();
