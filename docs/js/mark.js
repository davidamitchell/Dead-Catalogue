// Marks the selected item in a chart (W-0098): a ring on a halo and a text label naming it,
// drawn after every other mark so nothing covers them. The halo is the page colour, so the
// ring keeps its contrast whatever lies under it, and the label names the item without
// relying on colour. Loaded before each page script that has a selection.
"use strict";

// mark: a point {cx, cy, r} or a bar {x, y, width, height}, with an optional fill that redraws
// the item itself on top; W and H are the chart's size. With no label, the caller names the
// item another way (Lineup bolds the row's name, since a label would cover the next row).
function markSelected(svg, mark, label, W, H) {
  const NS = "http://www.w3.org/2000/svg";
  const add = (name, attrs, parent) => {
    const node = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    parent.appendChild(node);
    return node;
  };
  for (const old of svg.querySelectorAll(".selected-mark")) old.remove();
  const g = add("g", { class: "selected-mark", "pointer-events": "none" }, svg);
  const pad = 4;
  let cx, top, bottom;
  if ("r" in mark) {
    if (mark.fill) add("circle", { cx: mark.cx, cy: mark.cy, r: mark.r, fill: mark.fill }, g);
    const r = mark.r + pad;
    for (const [stroke, width] of [["var(--surface-1)", 6], ["var(--text-primary)", 2.5]]) {
      add("circle", { cx: mark.cx, cy: mark.cy, r, fill: "none", stroke, "stroke-width": width }, g);
    }
    cx = mark.cx; top = mark.cy - r; bottom = mark.cy + r;
  } else {
    if (mark.fill) add("rect", { x: mark.x, y: mark.y, width: mark.width, height: mark.height, rx: 4, fill: mark.fill }, g);
    const box = { x: mark.x - pad, y: mark.y - pad, width: mark.width + 2 * pad, height: mark.height + 2 * pad, rx: 6 };
    for (const [stroke, width] of [["var(--surface-1)", 6], ["var(--text-primary)", 2.5]]) {
      add("rect", { ...box, fill: "none", stroke, "stroke-width": width }, g);
    }
    cx = mark.x + mark.width / 2; top = box.y; bottom = box.y + box.height;
  }
  if (!label) return g;
  const size = 14;
  // Above the mark when there is room, otherwise below it; kept inside the chart's width.
  const y = top - 6 - size >= 0 ? top - 6 : Math.min(H - 2, bottom + 6 + size);
  const text = add("text", {
    x: cx, y, "font-size": size, "font-weight": 600, fill: "var(--text-primary)",
    stroke: "var(--surface-1)", "stroke-width": 4, "paint-order": "stroke", "stroke-linejoin": "round",
  }, g);
  text.textContent = label;
  const w = text.getComputedTextLength ? text.getComputedTextLength() : label.length * size * 0.6;
  const left = Math.max(2, Math.min(W - 2 - w, cx - w / 2));
  text.setAttribute("x", left);
  return g;
}
