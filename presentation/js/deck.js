/* Inspection Line deck engine — vanilla JS, works from file:// and http://.
 * Keys: → / Space / PgDn / Enter* next · ← / PgUp prev · Home / End · digits+G go to
 *       F fullscreen · P presenter view · O overview · B black · ? help
 * (*) on media / demo slides Enter is handled by the slide first. */
(function () {
  'use strict';
  const stage = document.getElementById('stage');
  const world = document.getElementById('world');
  const slides = Array.from(world.querySelectorAll(':scope > .slide'));
  const params = new URLSearchParams(location.search);
  const PRINT = params.has('print');
  const LINE = !PRINT && !params.has('classic');   // blueprint production line: stations pop out their slides
  document.body.classList.toggle('line', LINE);
  document.body.classList.toggle('dark', LINE);
  document.body.classList.toggle('classic', !PRINT && !LINE);
  const hooks = (window.DeckHooks = window.DeckHooks || {});
  const SECTIONS = [
    { key: 'opening', label: 'Opening' }, { key: 'problem', label: 'Problem' },
    { key: 'solution', label: 'Solution' }, { key: 'benefits', label: 'Benefits' },
    { key: 'close', label: 'Close' }, { key: 'appendix', label: 'Appendix' }];

  let cur = 0, step = 0;
  const steps = slides.map(s => {
    const els = Array.from(s.querySelectorAll('[data-step]'));
    return { els, max: els.reduce((m, e) => Math.max(m, +e.dataset.step || 0), 0) };
  });

  /* ---------- footer: section name + page number (sentence case, no chrome labels) ---------- */
  const coreTotal = slides.filter(s => s.dataset.section !== 'appendix').length;
  slides.forEach((s, i) => {
    s.dataset.index = i + 1;
    if (s.dataset.foot === 'none') return;
    const f = document.createElement('div');
    f.className = 'foot';
    const pg = s.dataset.section === 'appendix' ? 'Appendix' : `${i + 1} / ${coreTotal}`;
    f.innerHTML = `<span>${s.dataset.label || ''}</span><span class="pg">${pg}</span>`;
    if (s.dataset.footx) f.style.left = s.dataset.footx + 'px';
    s.appendChild(f);
  });

  /* ---------- progress bar ---------- */
  const prog = document.getElementById('progress');
  const segs = SECTIONS.filter(sec => sec.key !== 'appendix').map(sec => {
    const idx = slides.map((s, i) => s.dataset.section === sec.key ? i : -1).filter(i => i >= 0);
    const el = document.createElement('div'); el.className = 'seg'; el.style.setProperty('--n', idx.length || 1);
    el.innerHTML = '<i></i>'; el.title = sec.label; prog.appendChild(el);
    return { sec, idx, el };
  });
  const pageno = document.getElementById('pageno');
  const coreCount = slides.filter(s => s.dataset.section !== 'appendix').length;

  /* ---------- scaling ---------- */
  function fit() {
    const w = window.innerWidth, h = window.innerHeight;
    const k = Math.min(w / 1920, h / 1080);
    stage.style.transform = `translate(${(w - 1920 * k) / 2}px, ${(h - 1080 * k) / 2}px) scale(${k})`;
  }
  window.addEventListener('resize', fit); fit();

  /* ---------- rendering ---------- */
  function applySteps(i, n) {
    steps[i].els.forEach(e => e.classList.toggle('pending', !PRINT && (+e.dataset.step) > n));
  }
  function call(i, name, ...a) { const h = hooks[slides[i].id]; if (h && typeof h[name] === 'function') { try { return h[name](...a); } catch (err) { console.error(err); } } }

  /* ---------- production line: travel to a station, pop its slide out as a card ---------- */
  const STATION_OF = { 's-title': 0, 's-chain': 1, 's-bg': 1, 's-goal': 1, 's-flow': 2, 's-overkill': 2, 's-recheck': 2, 's-escape': 2,
    's-solution': 3, 's-walk': 3, 's-hmi': 3, 's-route': 3, 's-d1': 4, 's-d2': 4, 's-d3': 4, 's-d4': 4, 's-d5': 4, 's-d6': 4, 's-d7': 4, 's-d8': 4,
    's-conclude': 5, 's-action': 5, 's-thanks': 6, 's-refs': 6 };
  const FREE = new Set(['s-title', 's-thanks']);           // shown on the scene itself, no card
  const FULL = new Set(['s-walk', 's-hmi', 's-route']);    // full-screen views that zoom out of the station (3D, screen)
  const kind = i => FREE.has(slides[i].id) ? 'free' : FULL.has(slides[i].id) ? 'full' : 'card';
  const CARD = { x: 178, y: 23 };   // keep in step with body.line #world in line.css
  const STATION_NAME = ['Start of the line', 'Station 1 · Incoming boards', 'Station 2 · AOI check', 'Station 3 · AI double-check',
    'Station 4 · Manual review', 'Station 5 · QA gate', 'End of the line'];
  let tblock = null;
  if (LINE) {   // drawing-sheet title block under each card
    tblock = document.createElement('div'); tblock.id = 'tblock';
    tblock.innerHTML = '<div class="c st"><small>Station</small><b></b></div><div class="c ti"><small>Drawing</small><b></b></div><div class="c sp"><small>Speaker</small><b></b></div><div class="c sh"><small>Sheet</small><b></b></div>';
    world.appendChild(tblock);
  }
  function fillBlock(i) {
    if (!tblock) return;
    const s = slides[i], b = tblock.querySelectorAll('b');
    b[0].textContent = STATION_NAME[STATION_OF[s.id] ?? 0];
    b[1].textContent = (s.dataset.title || '').replace(/\s+—.*$/, '').replace(/\s*\(PDF p\d+\)/, '');
    b[2].textContent = s.dataset.speaker || '';
    b[3].textContent = s.dataset.section === 'appendix' ? 'Appendix' : `${String(i + 1).padStart(2, '0')} of ${coreTotal}`;
  }
  const tether = document.getElementById('tether'), tpath = tether && tether.querySelector('path');
  let lt = [];
  const later = (fn, ms) => lt.push(setTimeout(fn, ms));
  function show(i) {
    slides.forEach((el, k) => el.classList.toggle('active', k === i));
    world.classList.toggle('free', FREE.has(slides[i].id));
    world.classList.toggle('full', FULL.has(slides[i].id));
    document.body.classList.toggle('fullview', FULL.has(slides[i].id));
    document.body.classList.toggle('carded', !FREE.has(slides[i].id));
    fillBlock(i);
  }
  function cardIn(i) {
    show(i);
    const st = STATION_OF[slides[i].id] ?? 0;
    if (window.Line && !FREE.has(slides[i].id)) {
      const [sx, sy] = Line.screenPoint(st), full = FULL.has(slides[i].id);
      world.style.setProperty('--ox', (sx - (full ? 0 : CARD.x)) + 'px'); world.style.setProperty('--oy', (sy - (full ? 0 : CARD.y)) + 'px');
      if (tpath && !full) { tpath.setAttribute('d', `M${sx.toFixed(0)},${sy.toFixed(0)} C${(sx + 120).toFixed(0)},${(sy - 80).toFixed(0)} ${CARD.x - 60},${CARD.y + 120} ${CARD.x},${CARD.y + 160}`); later(() => tether.classList.add('on'), 280); }
    }
    world.classList.remove('out', 'sheet-out', 'sheet-in'); void world.offsetWidth; world.classList.add('in');
  }
  function cardOut(done) {
    if (tether) tether.classList.remove('on');
    document.body.classList.remove('carded');
    if (!world.classList.contains('in')) { done(); return; }
    world.classList.remove('in', 'sheet-out', 'sheet-in'); world.classList.add('out');
    later(() => { world.classList.remove('out'); slides.forEach(el => el.classList.remove('active')); done(); }, 250);
  }
  function lineGo(i, prev, instant) {
    lt.forEach(clearTimeout); lt = [];
    const st = STATION_OF[slides[i].id] ?? 0;
    document.querySelectorAll('#line-hud i').forEach((d, k) => d.classList.toggle('on', k <= st));
    if (!window.Line || instant) { window.Line && Line.jump(st); world.classList.remove('out', 'sheet-out', 'sheet-in'); if (FREE.has(slides[i].id)) { show(i); world.classList.add('in'); } else cardIn(i); return; }
    if (st === Line.station && !Line.moving && world.classList.contains('in') && kind(i) === 'full' && kind(prev) === 'full') {
      show(i);   // one full-screen view to the next: the slides animate it themselves (walk.js, hmi.js)
      return;
    }
    if (st === Line.station && !Line.moving && world.classList.contains('in') && kind(i) === 'card' && kind(prev) === 'card') {
      // same station: the current sheet slides out once, the next one slides in once
      const dir = i > prev ? 1 : -1;
      world.style.setProperty('--dir', dir);
      world.classList.remove('sheet-in'); world.classList.add('sheet-out');
      later(() => { show(i); world.classList.remove('sheet-out'); void world.offsetWidth; world.classList.add('sheet-in'); }, 160);
      later(() => world.classList.remove('sheet-in'), 420);
      return;
    }
    cardOut(() => Line.travel(st, () => cardIn(i)));
  }

  function go(i, s = 0, opts = {}) {
    i = Math.max(0, Math.min(slides.length - 1, i));
    const prev = cur;
    if (i !== prev || opts.force) {
      if (i !== prev) call(prev, 'leave');
      if (LINE) lineGo(i, prev, opts.force); else slides.forEach((el, k) => el.classList.toggle('active', k === i));
      cur = i;
      call(i, 'enter', i !== prev ? prev : -1);
      slideStart = Date.now();
    }
    step = s === 'max' ? steps[i].max : Math.max(0, Math.min(steps[i].max, s));
    applySteps(i, step);
    call(i, 'step', step);
    const s0 = slides[i];
    stage.classList.toggle('on-light', s0.classList.contains('paper'));
    pageno.textContent = s0.dataset.section === 'appendix' ? 'APPENDIX' : `${String(i + 1).padStart(2, '0')} / ${coreCount}`;
    segs.forEach(g => {
      const pos = g.idx.indexOf(i);
      let f = 0;
      if (g.idx.length && i > g.idx[g.idx.length - 1]) f = 100; else if (pos >= 0) f = (pos + 1) / g.idx.length * 100;
      g.el.style.setProperty('--fill', f + '%');
      g.el.firstChild.style.width = f + '%';
    });
    if (!PRINT) history.replaceState(null, '', '#' + (i + 1));
    syncPresenter();
  }
  function next() { if (call(cur, 'next') === true) return; if (step < steps[cur].max) go(cur, step + 1); else if (cur < slides.length - 1) go(cur + 1, 0); }
  function prev() { if (call(cur, 'prev') === true) return; if (step > 0) go(cur, step - 1); else if (cur > 0) go(cur - 1, 'max'); }

  /* ---------- keyboard ---------- */
  let typed = '';
  document.addEventListener('keydown', e => {
    if (e.target.closest && e.target.closest('input, textarea, select')) return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (overview.classList.contains('on')) { if (e.key === 'Escape' || e.key === 'o' || e.key === 'O') toggleOverview(); return; }
    if (call(cur, 'key', e) === true) { e.preventDefault(); return; }
    const k = e.key;
    if (/^[0-9]$/.test(k)) { typed += k; toast('Go to ' + typed + ' (press G)'); return; }
    switch (k) {
      case 'ArrowRight': case 'PageDown': case ' ': case 'Enter': case 'ArrowDown': e.preventDefault(); next(); break;
      case 'ArrowLeft': case 'PageUp': case 'Backspace': case 'ArrowUp': e.preventDefault(); prev(); break;
      case 'Home': go(0); break;
      case 'End': go(coreCount - 1); break;
      case 'g': case 'G': if (typed) { go(parseInt(typed, 10) - 1); typed = ''; } break;
      case 'f': case 'F': toggleFull(); break;
      case 'p': case 'P': openPresenter(); break;
      case 'o': case 'O': case 'Escape': if (k === 'Escape' && !overview.classList.contains('on')) { help.classList.remove('on'); break; } toggleOverview(); break;
      case 'b': case 'B': case '.': document.getElementById('blackout').classList.toggle('on'); break;
      case '?': case 'h': case 'H': help.classList.toggle('on'); break;
      default: return;
    }
    if (!/^[0-9]$/.test(k) && k !== 'g' && k !== 'G') typed = '';
  });
  window.addEventListener('hashchange', () => { const n = parseInt(location.hash.slice(1), 10); if (n && n - 1 !== cur) go(n - 1); });

  function toggleFull() {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen?.().catch(() => toast('Fullscreen blocked — press F11'));
    else document.exitFullscreen?.();
  }

  /* ---------- cursor auto-hide ---------- */
  let ct; document.addEventListener('mousemove', () => { document.body.classList.remove('hide-cursor'); clearTimeout(ct); ct = setTimeout(() => document.body.classList.add('hide-cursor'), 2500); });

  /* ---------- toast / help ---------- */
  const toastEl = document.getElementById('toast'); let tt;
  function toast(m) { if (PRINT) return; toastEl.textContent = m; toastEl.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => toastEl.classList.remove('on'), 1600); }
  window.DeckToast = toast;
  const help = document.getElementById('help');

  /* ---------- overview ---------- */
  const overview = document.getElementById('overview');
  function toggleOverview() {
    if (overview.classList.contains('on')) { overview.classList.remove('on'); overview.innerHTML = ''; return; }
    const grid = document.createElement('div'); grid.className = 'grid';
    slides.forEach((s, i) => {
      const t = document.createElement('div'); t.className = 'thumb' + (i === cur ? ' cur' : '');
      const inner = document.createElement('div'); inner.className = 'inner';
      const c = s.cloneNode(true); c.removeAttribute('id'); c.classList.add('active'); c.classList.remove('play', 'entering', 'leaving', 'rev');
      c.querySelectorAll('video').forEach(v => { v.removeAttribute('src'); v.preload = 'none'; });
      c.querySelectorAll('[data-step]').forEach(e => e.classList.remove('pending'));
      c.querySelectorAll('[id]').forEach(e => e.removeAttribute('id'));
      inner.appendChild(c); t.appendChild(inner);
      const lab = document.createElement('div'); lab.className = 'lab';
      lab.textContent = `${i + 1} · ${s.dataset.speaker || ''} · ${s.dataset.title || ''}`; t.appendChild(lab);
      t.onclick = () => { toggleOverview(); go(i); };
      grid.appendChild(t);
    });
    overview.appendChild(grid); overview.classList.add('on');
    requestAnimationFrame(() => grid.querySelectorAll('.thumb').forEach(t => { t.firstChild.style.transform = `scale(${t.clientWidth / 1920})`; }));
  }

  /* ---------- presenter view ---------- */
  let pw = null, slideStart = Date.now(), talkStart = null, timerId = null;
  function fmt(ms) { const s = Math.max(0, Math.round(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; }
  function openPresenter() {
    if (pw && !pw.closed) { pw.focus(); return; }
    pw = window.open('', 'pcb-presenter', 'width=1500,height=900');
    if (!pw) { toast('Pop-up blocked — allow pop-ups for presenter view'); return; }
    const base = location.href.replace(/[#?].*$/, '');
    pw.document.open();
    pw.document.write(`<!doctype html><html><head><meta charset="utf-8"><title>Presenter — AI-Powered PCB Visual Inspection</title><base href="${base}">
      <link rel="stylesheet" href="css/deck.css"><link rel="stylesheet" href="css/slides.css"><link rel="stylesheet" href="css/presenter.css"><link rel="stylesheet" href="css/benefits.css"></head>
      <body class="presenter"><div id="pv">
        <header><div id="pv-pos"></div><div id="pv-speaker"></div><div id="pv-timers"><span>Slide <b id="pv-slide">0:00</b></span><span>Talk <b id="pv-total">0:00</b></span><span>Plan <b id="pv-plan">0:00</b></span><button id="pv-reset">Reset timer</button></div></header>
        <main><section id="pv-cur-wrap"><div class="lbl">Current</div><div class="frame" id="pv-cur"></div></section>
        <section id="pv-right"><div class="lbl">Next</div><div class="frame small" id="pv-next"></div><div class="lbl">Speaker notes</div><div id="pv-notes"></div></section></main>
        <footer>← / → navigate (works in this window) · Enter = play / run on media slides · F fullscreen is in the audience window</footer>
      </div></body></html>`);
    pw.document.close();
    pw.document.addEventListener('keydown', e => { document.dispatchEvent(new KeyboardEvent('keydown', { key: e.key })); e.preventDefault(); });
    pw.document.getElementById('pv-reset').onclick = () => { talkStart = Date.now(); slideStart = Date.now(); };
    if (!talkStart) talkStart = Date.now();
    clearInterval(timerId); timerId = setInterval(tick, 500);
    setTimeout(syncPresenter, 60);
  }
  function cloneFor(i) {
    const c = slides[i].cloneNode(true); c.removeAttribute('id'); c.classList.add('active'); c.classList.remove('play', 'entering', 'leaving', 'rev');
    c.querySelectorAll('video').forEach(v => { v.removeAttribute('src'); v.preload = 'none'; });
    c.querySelectorAll('[id]').forEach(e => e.removeAttribute('id'));
    return c;
  }
  function plannedUntil(i) { let t = 0; for (let k = 0; k <= i; k++) t += (+slides[k].dataset.time || 0); return t; }
  function tick() {
    if (!pw || pw.closed) { clearInterval(timerId); return; }
    const d = pw.document; if (!d.getElementById('pv-slide')) return;
    const target = +slides[cur].dataset.time || 0, el = Date.now() - slideStart;
    d.getElementById('pv-slide').textContent = fmt(el) + (target ? ' / ' + fmt(target * 1000) : '');
    d.getElementById('pv-slide').className = target && el > target * 1000 + 5000 ? 'over' : '';
    d.getElementById('pv-total').textContent = fmt(Date.now() - (talkStart || Date.now()));
    d.getElementById('pv-plan').textContent = fmt(plannedUntil(cur) * 1000);
  }
  function syncPresenter() {
    if (!pw || pw.closed) return;
    const d = pw.document; if (!d.getElementById('pv-cur')) return;
    const put = (id, i) => {
      const box = d.getElementById(id); box.innerHTML = '';
      if (i >= slides.length) { box.innerHTML = '<div class="end">End of deck</div>'; return; }
      const inner = d.createElement('div'); inner.className = 'inner';
      const c = cloneFor(i);
      // Keep the conclusion layout in D's handoff preview, which uses ID-scoped styles.
      if (slides[cur].id === 's-d8' && slides[i].id === 's-conclude') c.id = slides[i].id;
      if (i === cur) c.querySelectorAll('[data-step]').forEach(e => e.classList.toggle('pending', (+e.dataset.step) > step));
      else c.querySelectorAll('[data-step]').forEach(e => e.classList.toggle('pending', (+e.dataset.step) > 0));
      inner.appendChild(d.importNode(c, true)); box.appendChild(inner);
      requestAnimationFrame(() => { inner.style.transform = `scale(${box.clientWidth / 1920})`; });
    };
    put('pv-cur', cur); put('pv-next', step < steps[cur].max ? cur : cur + 1);
    const s = slides[cur];
    d.getElementById('pv-pos').textContent = `Slide ${cur + 1} / ${slides.length}${steps[cur].max ? ` · build ${step}/${steps[cur].max}` : ''} — ${s.dataset.title || ''}`;
    d.getElementById('pv-speaker').textContent = `Speaker ${s.dataset.speaker || '—'}`;
    d.getElementById('pv-speaker').dataset.sp = s.dataset.speaker || '';
    const n = s.querySelector('aside.notes');
    d.getElementById('pv-notes').innerHTML = n ? n.innerHTML : '<p class="cue">(no notes)</p>';
    tick();
  }
  window.addEventListener('beforeunload', () => { if (pw && !pw.closed) pw.close(); });

  /* ---------- public API ---------- */
  window.Deck = { go, next, prev, get index() { return cur; }, get step() { return step; }, slides, toast };

  /* ---------- start ---------- */
  if (PRINT) {
    document.body.classList.add('print');
    const n = parseInt(params.get('slide') || '1', 10) - 1;
    go(n, 'max', { force: true });
  } else {
    const n = parseInt(location.hash.slice(1), 10);
    go(isNaN(n) ? 0 : n - 1, 0, { force: true });
  }
  document.fonts && document.fonts.ready.then(() => document.body.classList.add('fonts-ready'));
})();
