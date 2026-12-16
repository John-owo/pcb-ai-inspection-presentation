/* Blueprint production line (SVG, isometric) — the world the deck travels through.
 * Builds the line into <svg id="line-svg">, keeps boards moving on the belt, and moves a camera
 * from station to station. API (window.Line):
 *   travel(station, onArrive)  ease the camera to a station, then call onArrive (retargets if called again)
 *   jump(station)              place the camera instantly
 *   screenPoint(station)       where that station's machine sits on screen once the camera has arrived
 *   moving                     true while travelling
 */
(function () {
  'use strict';
  const svg = document.getElementById('line-svg');
  if (!svg) return;
  const NS = 'http://www.w3.org/2000/svg';
  const S = 66, C30 = Math.cos(Math.PI / 6), S30 = 0.5;
  const P = (x, y, z) => [(x - y) * C30 * S, (x + y) * S30 * S - z * S];
  const pts = a => a.map(p => P(...p).map(v => v.toFixed(1)).join(',')).join(' ');
  const cam = document.createElementNS(NS, 'g'); svg.appendChild(cam);
  const back = document.createElementNS(NS, 'g'), boardsL = document.createElementNS(NS, 'g'), front = document.createElementNS(NS, 'g');
  cam.append(back, boardsL, front);
  let L = back;
  function el(tag, attrs, parent = L) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; }
  function box(x, y, z, w, d, h, ct, cl, cr, parent) {
    const g = el('g', {}, parent);
    el('polygon', { points: pts([[x, y + d, z], [x + w, y + d, z], [x + w, y + d, z + h], [x, y + d, z + h]]), class: 'f ' + cl }, g);
    el('polygon', { points: pts([[x + w, y, z], [x + w, y + d, z], [x + w, y + d, z + h], [x + w, y, z + h]]), class: 'f ' + cr }, g);
    el('polygon', { points: pts([[x, y, z + h], [x + w, y, z + h], [x + w, y + d, z + h], [x, y + d, z + h]]), class: 'f ' + ct }, g);
    return g;
  }
  const M = ['m-t', 'm-l', 'm-r'], FR = ['fr-t', 'fr-l', 'fr-r'], PCB = ['pcb-t', 'pcb-l', 'pcb-r'];
  const mbox = (x, y, z, w, d, h, c = M, p) => box(x, y, z, w, d, h, c[0], c[1], c[2], p);
  const acc = (x, y, z, w, d, h, a, p) => box(x, y, z, w, d, h, a, a, a, p);
  function plate(x, y, z, text) {
    const [px, py] = P(x, y, z); const w = text.length * 13 + 34;
    el('rect', { x: px - 4, y: py - 36, width: w, height: 42, rx: 4, class: 'stn-plate' });
    el('text', { x: px + 13, y: py - 7, class: 'stn-label' }).textContent = text;
  }
  function dim(x0, x1, y, z, label) {        // blueprint dimension line with a label
    const a = P(x0, y, z), b = P(x1, y, z);
    el('line', { x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: 'dim' });
    el('line', { x1: a[0], y1: a[1] - 10, x2: a[0], y2: a[1] + 10, class: 'dim' });
    el('line', { x1: b[0], y1: b[1] - 10, x2: b[0], y2: b[1] + 10, class: 'dim' });
    el('text', { x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 - 12, class: 'dim-t', 'text-anchor': 'middle' }).textContent = label;
  }

  /* ---------- floor grid ---------- */
  const X0 = -8, X1 = 128;
  for (let x = X0; x <= X1; x += 2) el('line', { x1: P(x, -16, 0)[0], y1: P(x, -16, 0)[1], x2: P(x, 16, 0)[0], y2: P(x, 16, 0)[1], class: x % 10 === 0 ? 'grid strong' : 'grid' });
  for (let y = -16; y <= 16; y += 2) el('line', { x1: P(X0, y, 0)[0], y1: P(X0, y, 0)[1], x2: P(X1, y, 0)[0], y2: P(X1, y, 0)[1], class: 'grid' });

  /* ---------- conveyor ---------- */
  const BY = -1.2, BW = 2.4, BZ = 1.6;
  for (let x = X0 + 3; x < X1 - 4; x += 6) { mbox(x, BY + .1, 0, .35, .35, BZ, FR); mbox(x, BY + BW - .45, 0, .35, .35, BZ, FR); }
  mbox(X0 + 2, BY, BZ, X1 - X0 - 6, BW, .45, ['belt-t', 'belt-l', 'belt-r']);
  for (let x = X0 + 2.6; x < X1 - 4; x += 1.2) el('line', { x1: P(x, BY, BZ + .45)[0], y1: P(x, BY, BZ + .45)[1], x2: P(x, BY + BW, BZ + .45)[0], y2: P(x, BY + BW, BZ + .45)[1], class: 'stripe' });
  mbox(X0 + 2, BY - .25, BZ + .2, X1 - X0 - 6, .25, .45, FR);

  /* ---------- stations ---------- */
  const ST = [4, 20, 38, 56, 74, 92, 110];
  // 0 start: crate of fresh boards
  mbox(ST[0] - 4, -5.8, 0, 3, 3, 1.3); for (let k = 0; k < 4; k++) mbox(ST[0] - 3.6, -5.4, 1.3 + k * .18, 2.2, 1.6, .12, PCB);
  plate(ST[0] - 4, -5.8, 2.4, 'Start of the line');
  // 1 incoming boards: loader with a stack light
  mbox(ST[1] - 2, -5, 0, 4, 3, 2.6); acc(ST[1] - 1.6, -4.6, 1.2, 3.2, .1, .9, 'a4');
  mbox(ST[1] + 1.4, -4.2, 2.6, .3, .3, 1.6, FR); acc(ST[1] + 1.3, -4.3, 4.2, .5, .5, .35, 'a2'); acc(ST[1] + 1.3, -4.3, 4.55, .5, .5, .35, 'a3'); acc(ST[1] + 1.3, -4.3, 4.9, .5, .5, .35, 'a1');
  plate(ST[1] - 2, -5, 3.1, 'Station 1 · Incoming boards');
  dim(ST[1] - 2, ST[1] + 2, -5.6, 0, '400 mm');
  // 2 traditional AOI tunnel + inspector desk
  mbox(ST[2] - 2.5, BY - .8, 0, 5, .5, 4.2);
  mbox(ST[2] - 1, 3.4, 0, 3, 1.8, 1.7); mbox(ST[2] - .4, 3.8, 1.7, 1.6, 1, .1, PCB);
  L = front; mbox(ST[2] - 2.5, BY - .8, 3.7, 5, BW + 1.6, .9); mbox(ST[2] - 2.5, BY + BW + .3, 0, 5, .5, 4.2); acc(ST[2] - 2.0, BY + BW + .79, 2.2, 1.6, .02, 1.0, 'a1'); L = back;
  plate(ST[2] - 2.5, BY - .8, 5.7, 'Station 2 · AOI check');
  // 3 AI inspection hood, camera, ring light, monitor
  mbox(ST[3] - 2.8, BY - 1, 0, 5.6, .6, 4.6);
  mbox(ST[3] + 3.4, -4.2, 0, .3, .3, 3.0, FR); acc(ST[3] + 2.4, -4.25, 3.0, 2.4, .2, 1.6, 'chip'); acc(ST[3] + 2.55, -4.26, 3.15, 2.1, .02, 1.3, 'a2');
  L = front; mbox(ST[3] - 2.8, BY - 1, 4.2, 5.6, BW + 2, 1.0); acc(ST[3] - .35, BY + .85, 3.1, .7, .7, 1.1, 'chip'); acc(ST[3] - .8, BY + .4, 2.9, 1.6, 1.6, .2, 'a3');
  const beam = el('polygon', { points: pts([[ST[3] - .8, BY + .4, 2.9], [ST[3] + .8, BY + .4, 2.9], [ST[3] + 1.4, BY + 2.2, BZ + .45], [ST[3] - 1.4, BY + 2.2, BZ + .45]]), class: 'beam' });
  mbox(ST[3] - 2.8, BY + BW + .4, 0, 5.6, .6, 4.2); L = back;
  plate(ST[3] - 2.8, BY - 1, 6.1, 'Station 3 · AI double-check');
  // 4 diverter + manual review tray
  mbox(ST[4] - 1.5, -5.4, 0, 3.6, 3.0, 1.5); acc(ST[4] - 1.7, -5.6, 1.5, 4, 3.4, .25, 'a3'); mbox(ST[4] - 1, -5.0, 1.75, 2.6, 1.8, .12, PCB);
  acc(ST[4] - .3, BY - 1.6, BZ + .45, .4, 1.2, .6, 'a1');
  plate(ST[4] - 1.7, -5.6, 3.0, 'Station 4 · Manual review');
  // 5 QA gate arch with pass light
  mbox(ST[5] - 1.5, BY - .9, 0, 3, .5, 3.6);
  L = front; mbox(ST[5] - 1.5, BY - .9, 3.2, 3, BW + 1.8, .7); mbox(ST[5] - 1.5, BY + BW + .4, 0, 3, .5, 3.6); acc(ST[5] - .4, BY + BW + .89, 2.3, .8, .02, .6, 'a2'); L = back;
  plate(ST[5] - 1.5, BY - .9, 4.7, 'Station 5 · QA gate');
  // 6 end of line: shipping cartons
  mbox(ST[6] + 1, -5.6, 0, 2.6, 2.4, 1.6); mbox(ST[6] + 1.3, -5.3, 1.6, 2.0, 1.8, 1.3); mbox(ST[6] + 4, -5.6, 0, 2.2, 2.4, 1.4);
  plate(ST[6] + 1, -5.6, 3.6, 'End of the line · Ship');

  /* ---------- boards flowing on the belt ---------- */
  const boards = [];
  for (let k = 0; k < 12; k++) {
    const g = el('g', {}, boardsL);
    mbox(0, 0, 0, 1.9, 1.4, .14, PCB, g); acc(.6, .45, .14, .6, .5, .12, 'chip', g); acc(1.4, .25, .14, .25, .2, .1, 'chip', g);
    boards.push({ g, x: X0 + 3 + k * 11 });
  }

  /* ---------- camera ---------- */
  const ANCHOR_CARD = [205, 600], ANCHOR_FREE = [1250, 620];
  const FREE = new Set([0, 6]);                    // stops without a card (title, thank you)
  let camX = ST[0], from = ST[0], to = ST[0], t0 = 0, dur = 0, cb = null, target = 0;
  let anchor = ANCHOR_FREE.slice(), aFrom = anchor.slice(), aTo = anchor.slice();
  const camAt = (x, a) => { const [px, py] = P(x, -1, 1.6); return [a[0] - px, a[1] - py]; };
  function apply() { const [tx, ty] = camAt(camX, anchor); cam.setAttribute('transform', `translate(${tx.toFixed(1)},${ty.toFixed(1)})`); }
  let last = performance.now();
  function frame(now) {
    const dt = Math.min(50, now - last) / 1000; last = now;
    for (const b of boards) { b.x += dt * 1.25; if (b.x > X1 - 7) b.x = X0 + 2.6; const [px, py] = P(b.x, BY + .5, BZ + .45); b.g.setAttribute('transform', `translate(${px.toFixed(1)},${py.toFixed(1)})`); }
    if (dur > 0) {
      const k = Math.min(1, (now - t0) / dur), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      camX = from + (to - from) * e; anchor = [aFrom[0] + (aTo[0] - aFrom[0]) * e, aFrom[1] + (aTo[1] - aFrom[1]) * e];
      if (k >= 1) { dur = 0; const f = cb; cb = null; if (target === 3) flash(); f && f(); }
    }
    apply();
    requestAnimationFrame(frame);
  }
  function flash() { beam.classList.remove('on'); void beam.getBBox(); beam.classList.add('on'); }
  requestAnimationFrame(frame);

  window.Line = {
    travel(s, onArrive) {
      target = s; from = camX; to = ST[s]; aFrom = anchor.slice(); aTo = FREE.has(s) ? ANCHOR_FREE : ANCHOR_CARD;
      t0 = performance.now(); dur = Math.min(3000, 900 + Math.abs(to - from) * 85); cb = onArrive;
      if (Math.abs(to - from) < .01 && Math.abs(aTo[0] - anchor[0]) < 1) { dur = 0; cb = null; onArrive && onArrive(); }
    },
    jump(s) { target = s; camX = from = to = ST[s]; dur = 0; cb = null; anchor = (FREE.has(s) ? ANCHOR_FREE : ANCHOR_CARD).slice(); apply(); },
    screenPoint(s) { const a = FREE.has(s) ? ANCHOR_FREE : ANCHOR_CARD; const [tx, ty] = camAt(ST[s], a); const [px, py] = P(ST[s], -2, 3.4); return [px + tx, py + ty]; },
    get moving() { return dur > 0; },
    get station() { return target; },
    flash,
  };
})();
