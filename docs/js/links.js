// The links every page shares (W-0154, ADR-0035): a name that has a page is a link to it. The
// site build writes the addresses into data/links.json; a name with none stays as text.
// Loaded before the page's own script, which waits for `linksReady` before it draws.
"use strict";

const SITE = document.currentScript.src.replace(/js\/links\.js.*$/, "");
let ADDRESSES = { songs: {}, people: {}, states: {} };
const linksReady = fetch(`${SITE}data/links.json`)
  .then((res) => (res.ok ? res.json() : ADDRESSES))
  .then((found) => { ADDRESSES = found; })
  .catch(() => {});

function link(href, ...content) {
  const a = document.createElement("a");
  a.href = href.startsWith("#") || href.startsWith("?") ? href : SITE + href;
  a.append(...content);
  return a;
}

function timeNode(text) {
  const t = document.createElement("time");
  t.textContent = text;
  return t;
}

const songLink = (name) => (Object.hasOwn(ADDRESSES.songs, name) ? link(`songs/${ADDRESSES.songs[name]}.html`, name) : document.createTextNode(name));
const personLink = (name) => (Object.hasOwn(ADDRESSES.people, name) ? link(`people/${ADDRESSES.people[name]}.html`, name) : document.createTextNode(name));
const yearLink = (year) => link(`years.html#${year}`, timeNode(String(year)));

// A show's address on this site: its date, and the show of the day when it is not the first.
const showId = (date, n) => `${date}${n > 1 ? `-${n}` : ""}`;
const showHref = (date, n) => `show.html#${showId(date, n)}`;

// A show's date as a node, and as a link to One show.
function showWhen(date, n) {
  const span = document.createElement("span");
  span.append(timeNode(date), n > 1 ? ` (show ${n})` : "");
  return span;
}
const showLink = (date, n) => link(showHref(date, n), showWhen(date, n));

// A location with its state's code linked to the state's page.
function placeNodes(place) {
  const [, city, code] = /^(.*?),\s*([A-Z]{2})$/.exec(place) || [];
  if (!code || !Object.hasOwn(ADDRESSES.states, code)) return [place];
  const [name, address] = ADDRESSES.states[code];
  const abbr = document.createElement("abbr");
  abbr.title = name;
  abbr.textContent = code;
  return [`${city}, `, link(`states/${address}.html`, abbr)];
}

// Nodes with a separator between them: ["a", "b"] and ", " give a, b.
const spaced = (nodes, sep) => nodes.flatMap((n, i) => (i ? [sep, n] : [n]));

// A text with the names in it made links: `names` lists each as [kind, name], in order.
const KIND_LINKS = {
  song: songLink, person: personLink, year: yearLink, show: showLink,
  page: (name, href) => link(href, name),
};
function linkedText(text, names = []) {
  const out = [];
  let rest = text;
  for (const [kind, ...name] of names) {
    const at = rest.indexOf(name[0]);
    if (at < 0) continue;
    if (at) out.push(rest.slice(0, at));
    out.push(KIND_LINKS[kind](...name));
    rest = rest.slice(at + name[0].length);
  }
  if (rest) out.push(rest);
  return out;
}

// A link to something this page itself can show. A plain tap shows it in place, with no history
// entry, so Back still leaves the page in one press; any other use of the link (a new tab, a
// copied address) is the browser's.
function hereLink(href, text, show) {
  const a = link(href, text);
  a.addEventListener("click", (e) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    show();
  });
  return a;
}

// Previous and next (W-0155): the same words, look and behaviour as the show pages
// (src/pages.py, `steps`). `to` is [address, name node], or null at an end.
function drawSteps(nav, thing, before, after) {
  const one = (word, rel, to) => {
    const box = to ? link(to[0]) : document.createElement("span");
    box.className = "step-link";
    if (to) box.rel = rel;
    const label = document.createElement("strong");
    label.textContent = rel === "prev" ? `‹ ${word} ${thing}` : `${word} ${thing} ›`;
    const name = document.createElement("span");
    name.append(to ? to[1] : "None");
    box.append(label, name);
    return box;
  };
  nav.replaceChildren(one("Previous", "prev", before), one("Next", "next", after));
}

// Keeps a selection in the address without adding a history entry.
function keepInAddress(key, value) {
  const url = new URL(location.href);
  url.searchParams.set(key, value);
  history.replaceState(null, "", url);
}
const askedFor = (key) => new URL(location.href).searchParams.get(key);
