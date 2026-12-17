/* 3D walkthrough cards (Part C, slides 10 and 12). One clean Blender render of the line
 * (media/walk/walk.mp4) is cut into stops (js/walk-data.js); every stop is also a still.
 * data-holds   which stop each state shows (state = the deck's build step)
 * data-stepmap which of the four process steps under the frame is lit in each state
 * data-auto    on entering forward, fly in from the stop before the first one (slide 12)
 * → moves on: the words beside the frame change AT ONCE, so the speaker can talk while the camera
 *   moves (a short, sped-up clip); the labels in the frame appear when the camera arrives.
 *   → again during a move skips to its end. ← goes back one state at once.
 * Without video (PDF, codec trouble, file missing) the stills cross-fade instead. */
(function () {
  'use strict';
  const D = window.WALK_DATA;
  const H = (window.DeckHooks = window.DeckHooks || {});
  if (!D) return;
  const PRINT = new URLSearchParams(location.search).has('print');
  const RATE = { '0-1': 3.0, '1-2': 2.2, '2-3': 1.7, '3-4': 3.0 };   // clip speed per stop pair: each move takes about 3-4 s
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
    const v = slide.querySelector('video');
    const imgs = Array.from(slide.querySelectorAll('img.hold')), svg = slide.querySelector('svg.wlines');
    const calls = Array.from(slide.querySelectorAll('.wc'));
    const says = Array.from(slide.querySelectorAll('.cx-say [data-state]'));
    const steps = Array.from(slide.querySelectorAll('.cx-steps li'));
    let at = -1, shown = -1, front = 0, jump = true, playing = null, raf = 0, noVideo = PRINT || !v;
    if (!noVideo) { v.src = D.video; v.addEventListener('error', () => { noVideo = true; }); }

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

    function still(h, fade) {   // put stop h's still on top
      const src = D.holds[h].img, cur = imgs[front];
      if (!cur.getAttribute('src') || !fade) { cur.src = src; cur.classList.add('on'); imgs[1 - front].classList.remove('on'); }
      else if (!cur.src.endsWith(src)) { const nx = imgs[1 - front]; nx.src = src; nx.classList.add('on'); cur.classList.remove('on'); front = 1 - front; }
      shown = h;
    }
    function words(k) {   // the text beside the frame and the lit process step: always at once
      says.forEach(el => el.classList.toggle('on', +el.dataset.state === k));
      const st = stepmap[k] ?? 0;
      steps.forEach((li, i) => { li.classList.toggle('on', i === st); li.classList.toggle('done', i < st); });
    }
    function labels(k) { calls.forEach(c => { const on = k !== null && +c.dataset.state === k; c.classList.toggle('on', on); c._g && c._g.classList.toggle('on', on); }); }

    function stop() { if (playing) { cancelAnimationFrame(raf); clearTimeout(playing.timer); v.pause(); playing = null; slide.classList.remove('playing'); } }
    function arrive(k) { stop(); still(holds[k], false); labels(k); }

    function fly(fromHold, k) {   // camera move from stop fromHold to state k's stop; words are already up
      stop();
      const a = D.holds[fromHold].t, b = D.holds[holds[k]].t;
      if (noVideo || v.readyState < 1 || b <= a) { still(holds[k], true); labels(k); return; }
      const p = playing = { to: k };
      labels(null);
      const go = () => {
        if (p !== playing) return;
        v.playbackRate = RATE[`${fromHold}-${holds[k]}`] || 2;
        const pr = v.play();
        if (pr && pr.catch) pr.catch(() => { if (p === playing) arrive(k); });
        const on = () => { if (p === playing) slide.classList.add('playing'); };
        if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(on); else v.addEventListener('playing', on, { once: true });
        const tick = () => {
          if (p !== playing) return;
          if (v.currentTime >= b - 0.5 / D.fps || v.ended) { arrive(k); return; }
          raf = requestAnimationFrame(tick);
        };
        raf = requestAnimationFrame(tick);
      };
      p.timer = setTimeout(() => { if (p === playing && !slide.classList.contains('playing')) arrive(k); }, 2500);   // video stuck → still
      if (Math.abs(v.currentTime - a) > 0.02) { v.addEventListener('seeked', go, { once: true }); v.currentTime = a; } else go();
    }

    function paint(k, instant) {   // show state k
      k = Math.max(0, Math.min(holds.length - 1, k));
      const prev = at; at = k;
      words(k);
      if (instant || PRINT) { arrive(k); return; }
      if (k === prev + 1 && holds[k] !== holds[prev]) fly(holds[prev], k);   // forward to a new stop: camera move
      else arrive(k);                                                       // same stop, or backwards: at once
    }

    paint(0, true);
    return {
      enter(prev) {
        stop();
        const fwd = prev < 0 || prev < window.Deck.index;
        if (slide.dataset.auto && fwd && !PRINT && holds[0] > 0) {   // slide 12: fly in from the previous stop
          at = 0; words(0); still(holds[0] - 1, false); labels(null);
          setTimeout(() => { if (at === 0 && window.Deck.slides[window.Deck.index] === slide) fly(holds[0] - 1, 0); }, 350);
          jump = false; slide._auto = true;
        } else jump = true;                    // the deck calls step() right after enter()
      },
      leave() { stop(); },
      step(n) { if (slide._auto) { slide._auto = false; return; } paint(n, jump); jump = false; },
      next() { if (playing) { arrive(playing.to); return true; } return false; },
      get at() { return at; }, get playing() { return !!playing; }
    };
  }

  document.querySelectorAll('.slide.walk').forEach(s => { H[s.id] = setup(s); });
})();
