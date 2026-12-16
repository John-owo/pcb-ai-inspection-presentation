/* Staged 3D walkthrough (Part C). One clean Blender render of the line (media/walk/walk.mp4)
 * is cut into stops (js/walk-data.js, written by animation/encode_walk.py).
 * A slide lists its stops in data-holds; each → plays the clip to the next stop and holds there,
 * ← jumps back to the previous stop at once. → while a clip plays skips to its stop.
 * Every stop is also a still image, so the slide works without video (offline, codec trouble).
 * data-auto: play from the first to the second stop as soon as the slide is entered forward. */
(function () {
  'use strict';
  const D = window.WALK_DATA;
  const H = (window.DeckHooks = window.DeckHooks || {});
  if (!D) return;
  const PRINT = new URLSearchParams(location.search).has('print');
  const RATE = { '0-1': 1.6, '1-2': 1.45, '2-3': 1.25, '3-4': 1.45 };   // clip speed per stop pair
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
    const v = slide.querySelector('video'), img = slide.querySelector('img.hold'), svg = slide.querySelector('svg.wlines');
    const calls = Array.from(slide.querySelectorAll('.wc'));
    const steps = Array.from(slide.querySelectorAll('.wsteps li'));
    let at = 0, playing = null, raf = 0, noVideo = PRINT;
    if (!PRINT) { v.src = D.video; v.addEventListener('error', () => { noVideo = true; }); }

    /* leader lines + label positions, once (stills never move) */
    calls.forEach(c => {
      const h = +c.dataset.hold, p = pointOf(h, c.dataset.at);
      if (!p) { c.remove(); return; }
      const [dx, dy] = c.dataset.off.split(',').map(Number);
      const lx = p[0] + dx, ly = p[1] + dy;
      c.style.left = lx + 'px'; c.style.top = ly + 'px';
      c.classList.toggle('left', dx < 0);
      const g = document.createElementNS(NS, 'g'); g.dataset.hold = h; g.setAttribute('class', c.className.replace('wc', 'wl'));
      const ex = dx < 0 ? lx + 2 : lx - 2;   // leader ends at the label's near edge (labels grow away from the point)
      const l = document.createElementNS(NS, 'path'); l.setAttribute('d', `M${p[0]},${p[1]} L${p[0] + dx * .5},${ly} L${ex},${ly}`);
      const d = document.createElementNS(NS, 'circle'); d.setAttribute('cx', p[0]); d.setAttribute('cy', p[1]); d.setAttribute('r', 7);
      g.append(l, d); svg.appendChild(g); c._g = g;
    });

    function paint(k, still) {   // show stop k (index into holds)
      at = k;
      const h = holds[k];
      if (still !== false) { img.src = D.holds[h].img; img.classList.remove('off'); }
      calls.forEach(c => { const on = +c.dataset.hold === h; c.classList.toggle('on', on); c._g && c._g.classList.toggle('on', on); });
      const st = h === 0 ? 0 : h === 1 ? 1 : h <= 3 ? 2 : 3;
      steps.forEach((li, i) => { li.classList.toggle('on', i === st); li.classList.toggle('done', i < st); });
    }
    function hideCalls() { calls.forEach(c => { c.classList.remove('on'); c._g && c._g.classList.remove('on'); }); }
    function stop() { if (playing) { cancelAnimationFrame(raf); clearTimeout(playing.timer); v.pause(); playing = null; slide.classList.remove('playing'); } }
    function finish() { const k = playing ? playing.to : at; stop(); paint(k); }

    function play(k) {   // from stop at → stop k (k = at + 1)
      stop();
      const a = D.holds[holds[at]].t, b = D.holds[holds[k]].t;
      if (noVideo || v.readyState < 1) { paint(k); return; }
      playing = { to: k };
      slide.classList.add('playing'); hideCalls();
      const p = playing;
      const go = () => {
        if (p !== playing) return;
        v.playbackRate = RATE[`${holds[at]}-${holds[k]}`] || 1.3;
        const pr = v.play();
        if (pr && pr.catch) pr.catch(() => { if (p === playing) finish(); });
        const shown = () => { if (p === playing) img.classList.add('off'); };
        if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(shown); else v.addEventListener('playing', shown, { once: true });
        const tick = () => {
          if (p !== playing) return;
          if (v.currentTime >= b - 0.5 / D.fps || v.ended) { finish(); return; }
          raf = requestAnimationFrame(tick);
        };
        raf = requestAnimationFrame(tick);
      };
      p.timer = setTimeout(() => { if (p === playing && !img.classList.contains('off')) finish(); }, 2500);   // video stuck → still
      if (Math.abs(v.currentTime - a) > 0.02) { v.addEventListener('seeked', go, { once: true }); v.currentTime = a; } else go();
    }

    if (PRINT) {   // PDF: a storyboard of the stops instead of one frame
      const pb = slide.querySelector('.wprint');
      if (pb) {
        pb.innerHTML = holds.map((h, i) => `<figure><img src="${D.holds[h].img}" alt=""><figcaption>${i + 1} · ${(steps[Math.min(3, h === 0 ? 0 : h === 1 ? 1 : h <= 3 ? 2 : 3)] || {}).textContent || ''}${h === 2 ? ': board 01' : h === 3 ? ': board 02' : ''}</figcaption></figure>`).join('');
        slide.classList.add('printboard');
      }
    }

    return {
      enter(prev) {
        stop();
        const fwd = prev < 0 || prev < window.Deck.index;
        if (slide.dataset.auto && fwd && !PRINT) {
          paint(0);
          slide.classList.add('zoomout'); setTimeout(() => slide.classList.remove('zoomout'), 700);
          setTimeout(() => { if (at === 0 && window.Deck.slides[window.Deck.index] === slide) play(1); }, 650);
        } else paint(slide.dataset.auto ? holds.length - 1 : at);
      },
      leave() { stop(); },
      step(n) {
        if (slide.dataset.auto) return;
        if (n === at + 1 && !playing && !PRINT) play(n); else { stop(); paint(n); }
      },
      next() { if (playing) { finish(); return true; } return false; },
      get at() { return at; }, get playing() { return !!playing; }
    };
  }

  document.querySelectorAll('.slide.walk').forEach(s => { H[s.id] = setup(s); });
})();
