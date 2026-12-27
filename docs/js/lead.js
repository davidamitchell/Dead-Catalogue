// A page's lead (W-0097): the numbers a reader sees first, read from data/leads.json, which
// the site build writes from the same views the page draws. The page names itself in
// data-page on the #lead box.
"use strict";

(() => {
  const box = document.getElementById("lead");
  if (!box) return;
  const base = document.currentScript.src.replace(/js\/lead\.js.*$/, "");
  fetch(`${base}data/leads.json`)
    .then((res) => (res.ok ? res.json() : {}))
    .then((leads) => {
      for (const [value, label] of leads[box.dataset.page] || []) {
        const item = document.createElement("div");
        item.className = "lead-item";
        const v = document.createElement("strong");
        v.textContent = value;
        const l = document.createElement("span");
        l.textContent = label;
        item.append(v, l);
        box.append(item);
      }
    })
    .catch(() => {});
})();
