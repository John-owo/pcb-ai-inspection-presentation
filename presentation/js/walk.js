/* 3D walkthrough cards (Part C, slides 10 and 12). Each state of a slide shows one still from the
 * Blender render of the line (media/walk/hold_N.jpg, js/walk-data.js) inside the card's frame.
 * data-holds   which still each state shows (state = the deck's build step)
 * data-stepmap which of the four process steps under the frame is lit in each state
 * → / ← change the still at once with a short cross-fade: no clip to wait for while speaking.
 * Labels (.wc[data-state]) point at anchors projected from the 3D scene (1920×1080 still coordinates). */
(function () {
  'use strict';
  const D = window.WALK_DATA;
  const H = (window.DeckHooks = window.DeckHooks || {});
  if (!D) return;
  const NS = 'http://www.w3.org/2000/svg';

  function pointOf(h, at) {
    const a = D.holds[h].anchors, avg = ks => { const p = ks.map(k => a[k]).filter(Boolean); return p.length === ks.length ? [p.reduce((s, q) => s + q[0], 0) / p.length, p.reduce((s, q) => s + q[1], 0) / p.length] : null; };
    if (at === 'boardA' || at === 'boardB') return avg([0, 1, 2, 3].map(i => `anc_Board${at.slice(-1)}_c${i}`));
    if (at === 'screen') { const p = [0, 1, 2, 3].map(i => a[`anc_screen_c${i}`]); return p.every(Boolean) ? [Math.max(p[1][0], p[2][0]), (p[1][1] + p[2][1]) / 2] : null; }
    if (at === 'station') return a.anc_station ? [a.anc_station[0], a.anc_station[1] + 120] : null;
    return a[at] || null;
  }

  function setup(slide) {
    const holds = slide.dataset.holds.split(',').map(Number);
    const stepmap = (slide.dataset.stepmap || '').split(',').map(Number);
    const imgs = Array.from(slide.querySelectorAll('img.hold')), svg = slide.querySelector('svg.wlines');
    const calls = Array.from(slide.querySelectorAll('.wc'));
    const says = Array.from(slide.querySelectorAll('.cx-say [data-state]'));
    const steps = Array.from(slide.querySelectorAll('.cx-steps li'));
    let at = -1, front = 0, jump = true;

    /* leader lines + label positions, once (stills never move) */
    calls.forEach(c => {
      const h = holds[+c.dataset.state], p = pointOf(h, c.dataset.at);
      if (!p) { c.remove(); return; }
      const [dx, dy] = c.dataset.off.split(',').map(Number);
      const lx = p[0] + dx, ly = p[1] + dy;
      c.style.left = lx + 'px'; c.style.top = ly + 'px';
      c.classList.toggle('left', dx < 0);
      const g = document.createElementNS(NS, 'g'); g.dataset.state = c.dataset.state; g.setAttribute('class', c.className.replace('wc', 'wl'));
      const ex = dx < 0 ? lx + 2 : lx - 2;   // leader ends at the label's near edge (labels grow away from the point)
      const l = document.createElementNS(NS, 'path'); l.setAttribute('d', `M${p[0]},${p[1]} L${p[0] + dx * .5},${ly} L${ex},${ly}`);
      const d = document.createElementNS(NS, 'circle'); d.setAttribute('cx', p[0]); d.setAttribute('cy', p[1]); d.setAttribute('r', 11);
      g.append(l, d); svg.appendChild(g); c._g = g;
    });

    function paint(k, instant) {   // show state k
      k = Math.max(0, Math.min(holds.length - 1, k));
      const src = D.holds[holds[k]].img;
      const cur = imgs[front];
      if (!cur.getAttribute('src') || instant) {
        cur.src = src; cur.classList.add('on'); imgs[1 - front].classList.remove('on');
      } else if (!cur.src.endsWith(src)) {   // cross-fade to the other layer
        const nx = imgs[1 - front];
        nx.src = src; nx.classList.add('on'); cur.classList.remove('on'); front = 1 - front;
      }
      at = k;
      calls.forEach(c => { const on = +c.dataset.state === k; c.classList.toggle('on', on); c._g && c._g.classList.toggle('on', on); });
      says.forEach(el => el.classList.toggle('on', +el.dataset.state === k));
      const st = stepmap[k] ?? 0;
      steps.forEach((li, i) => { li.classList.toggle('on', i === st); li.classList.toggle('done', i < st); });
    }

    paint(0, true);
    return {
      enter() { jump = true; },                 // the deck calls step() right after enter()
      step(n) { paint(n, jump); jump = false; },
      get at() { return at; }
    };
  }

  document.querySelectorAll('.slide.walk').forEach(s => { H[s.id] = setup(s); });
})();
