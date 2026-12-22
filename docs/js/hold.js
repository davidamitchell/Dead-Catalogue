// Press and hold, then drag (W-0100; the owner's pick, 2026-12-22). On a touch screen a chart
// never takes over the page: a swipe that starts on it scrolls, and a pinch zooms. Holding a
// finger still for HOLD_MS starts reading; while reading, the finger moves the selection and
// the page stays put; lifting keeps the selection. A quick tap reads and keeps the mark under
// it. A mouse reads on press and drag, as before.
"use strict";

const HOLD_MS = 300;
const SLOP = 8; // px a finger may wander before the hold counts as a swipe

function holdToRead(target, { move, lift, cancel = () => {}, touchOnly = false }) {
  target.classList.add("hold");
  let timer = null, reading = false, startX = 0, startY = 0, startT = 0, last = null, moved = false, multi = false;
  const at = (t) => ({ clientX: t.clientX, clientY: t.clientY });
  const stop = () => { clearTimeout(timer); timer = null; };

  target.addEventListener("touchstart", (e) => {
    // A second finger means a pinch or a two-finger gesture: never a read and never a tap.
    if (e.touches.length !== 1) { multi = true; stop(); if (reading) { reading = false; cancel(); } return; }
    multi = false;
    const t = e.touches[0];
    startX = t.clientX; startY = t.clientY; startT = Date.now(); last = at(t); moved = false;
    timer = setTimeout(() => {
      timer = null; reading = true;
      if (navigator.vibrate) navigator.vibrate(10);
      move(last);
    }, HOLD_MS);
  }, { passive: true });

  target.addEventListener("touchmove", (e) => {
    const t = e.touches[0];
    last = at(t);
    if (reading) { e.preventDefault(); move(last); return; }
    if (Math.hypot(t.clientX - startX, t.clientY - startY) > SLOP) { moved = true; stop(); }
  }, { passive: false });

  target.addEventListener("touchend", (e) => {
    const quickTap = !reading && !moved && !multi && Date.now() - startT < HOLD_MS;
    stop();
    if (e.touches.length) return; // a finger is still down
    if (multi) { multi = false; return; }
    if (reading) { reading = false; e.preventDefault(); lift(last); return; }
    if (quickTap) { e.preventDefault(); lift(last); }
  }, { passive: false });

  target.addEventListener("touchcancel", () => { stop(); if (reading) { reading = false; cancel(); } });
  target.addEventListener("contextmenu", (e) => { if (reading || timer) e.preventDefault(); });

  // A mouse or pen reads while pressed and keeps the mark on release.
  if (touchOnly) return;
  let pressing = false;
  target.addEventListener("pointerdown", (e) => {
    if (e.pointerType === "touch") return;
    pressing = true; target.setPointerCapture(e.pointerId); move(at(e));
  });
  target.addEventListener("pointermove", (e) => { if (pressing && e.pointerType !== "touch") move(at(e)); });
  target.addEventListener("pointerup", (e) => { if (!pressing || e.pointerType === "touch") return; pressing = false; lift(at(e)); });
  target.addEventListener("pointercancel", (e) => { if (e.pointerType !== "touch" && pressing) { pressing = false; cancel(); } });
}

// For a chart whose marks already answer a tap or hover (an onclick or onpointermove on the
// chart or on a mark): press and hold, then drag, previews each mark under the finger the way
// hover or tap does, and lifting taps the mark. Mouse clicks keep their own handlers.
function holdOnTaps(container) {
  if (!container || container.dataset.hold) return;
  container.dataset.hold = "1";
  const find = (evt) => {
    let n = document.elementFromPoint(evt.clientX, evt.clientY);
    while (n && n !== container.parentNode) {
      if (n.onclick || n.onpointermove) return n;
      n = n.parentNode;
    }
    return null;
  };
  const as = (evt, n) => ({ clientX: evt.clientX, clientY: evt.clientY, pointerType: "touch", target: n, currentTarget: n, preventDefault() {}, stopPropagation() {} });
  holdToRead(container, {
    touchOnly: true,
    move: (evt) => { const n = find(evt); if (n) (n.onpointermove || n.onclick).call(n, as(evt, n)); },
    lift: (evt) => { const n = find(evt); if (n && n.onclick) n.onclick.call(n, as(evt, n)); },
  });
}
