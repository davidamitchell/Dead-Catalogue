// A page's lead (W-0097): the numbers a reader sees first, read from data/leads.json, which
// the site build writes from the same views the page draws. The page names itself in
// data-page on the #lead box. A name in a figure is a link: an item's third part lists its names
// as [kind, name], and docs/js/links.js (loaded first) makes the links.
"use strict";

(() => {
  const box = document.getElementById("lead");
  if (!box) return;
  Promise.all([fetch(`${SITE}data/leads.json`).then((res) => (res.ok ? res.json() : {})), linksReady])
    .then(([leads]) => {
      for (const [value, label, names] of leads[box.dataset.page] || []) {
        const item = document.createElement("div");
        item.className = "lead-item";
        const v = document.createElement("strong");
        v.append(...linkedText(value, names));
        const l = document.createElement("span");
        l.append(...linkedText(label, names));
        item.append(v, l);
        box.append(item);
      }
    })
    .catch(() => {});
})();
