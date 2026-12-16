/* Inspection screen, concept demo (Part C). Everything shown is SCRIPTED (js/hmi-data.js, from
 * animation/demo_flags.py); no model runs. The screen says so in its title bar and status bar.
 * Steps (→): 0 AOI alarms waiting · 1 AI checks each alarm · 2 evidence for the inspector · 3 route.
 * Extra controls for questions: 1–6 (or click) zoom to an alarm, 0 / Fit = whole board,
 * click Board 01 in the queue to see the board that went straight back to the line. */
(function () {
  'use strict';
  const D = window.HMI_DATA;
  const H = (window.DeckHooks = window.DeckHooks || {});
  const slide = document.getElementById('s-hmi');
  if (!slide || !D) return;
  const PRINT = new URLSearchParams(location.search).has('print');
  const $ = id => document.getElementById(id);
  const img = $('hmi-img'), boxes = $('hmi-boxes'), list = $('hmi-list'), strip = $('hmi-strip'), pan = $('hmi-pan'), scan = $('hmi-scan');
  const VERDICT = { false: 'False alarm', defect: 'Defect', unsure: 'Not sure' };
  let board = '02', state = 0, sweep = null, sel = 0;

  /* ---------- clock (local time; the only "live" thing on the screen) ---------- */
  const clock = $('hmi-clock');
  const tickClock = () => { const d = new Date(); clock.textContent = d.toTimeString().slice(0, 8); };
  tickClock(); if (!PRINT) setInterval(tickClock, 1000);

  /* ---------- build ---------- */
  function build() {
    const B = D[board];
    img.src = B.img; img.alt = `Top-camera image of board ${board}`;
    $('hmi-title').textContent = `Board ${board} · top camera`;
    $('hmi-n').textContent = B.flags.length;
    boxes.innerHTML = ''; list.innerHTML = '';
    B.flags.forEach(f => {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'hb'; b.dataset.id = f.id;
      b.style.left = f.box[0] * 100 + '%'; b.style.top = f.box[1] * 100 + '%'; b.style.width = f.box[2] * 100 + '%'; b.style.height = f.box[3] * 100 + '%';
      b.innerHTML = `<i>${f.id}</i>`; b.onclick = () => focus(f.id);
      boxes.appendChild(b);
      const li = document.createElement('li'); li.dataset.id = f.id;
      li.innerHTML = `<img src="${f.img}" alt=""><div class="t"><p class="r"><i>${f.id}</i><b>${f.ref}</b><span class="aoi">AOI: ${f.aoi}</span></p>
        <p class="v"><span class="chip"></span><span class="why"></span></p></div>`;
      li.onclick = () => focus(f.id);
      list.appendChild(li);
    });
    strip.innerHTML = '<p class="legend"><span class="lg aoi">AOI alarm, waiting</span><span class="lg false">False alarm, cleared</span><span class="lg defect">Defect</span><span class="lg unsure">Not sure</span></p>' +
      '<div class="ev"><p class="h-lab">Sent to the inspector, with pictures</p><div class="tiles">' +
      B.flags.filter(f => f.verdict !== 'false').map(f => `<figure class="${f.verdict}"><img src="${f.img}" alt=""><figcaption><b>${f.cls}</b>${f.ref}</figcaption></figure>`).join('') + '</div></div>';
    queue();
  }

  function setVerdict(f, on) {
    const b = boxes.querySelector(`[data-id="${f.id}"]`), li = list.querySelector(`[data-id="${f.id}"]`);
    ['false', 'defect', 'unsure', 'checking'].forEach(c => { b.classList.remove(c); li.classList.remove(c); });
    const chip = li.querySelector('.chip'), why = li.querySelector('.why');
    if (on === 'checking') { b.classList.add('checking'); li.classList.add('checking'); chip.textContent = 'AI checking'; why.textContent = ''; return; }
    if (on) { b.classList.add(f.verdict); li.classList.add(f.verdict); chip.textContent = f.verdict === 'defect' ? f.cls : VERDICT[f.verdict]; why.textContent = f.ai; }
    else { chip.textContent = 'Waiting for AI'; why.textContent = ''; }
  }

  function counts() {
    const n2 = D['02'].flags, done = state >= 1;
    const cleared = 2 + (done ? n2.filter(f => f.verdict === 'false').length : 0);
    const toInsp = state >= 3 ? n2.filter(f => f.verdict !== 'false').length : 0;
    $('hmi-count').innerHTML = `<dt>Boards</dt><dd>2</dd><dt>AOI alarms</dt><dd>${2 + n2.length}</dd><dt>Cleared by AI</dt><dd class="go">${cleared}</dd><dt>Areas sent to a person</dt><dd class="stop">${toInsp}</dd>`;
  }
  function queue() {
    const routed = state >= 3;
    $('hmi-queue').innerHTML =
      `<li class="wait"><b>Board 03</b><span>at the AOI</span></li>` +
      `<li class="b02 ${board === '02' ? 'on' : ''} ${routed ? 'stop' : ''}" data-b="02"><b>Board 02</b><span>${routed ? 'To an inspector · 4 areas' : state >= 1 ? 'AI checked 6 alarms' : '6 AOI alarms'}</span></li>` +
      `<li class="b01 go ${board === '01' ? 'on' : ''}" data-b="01"><b>Board 01</b><span>2 false alarms · back to the line</span></li>`;
    $('hmi-queue').querySelectorAll('[data-b]').forEach(li => li.onclick = () => showBoard(li.dataset.b));
  }
  function msg(t) { $('hmi-msg').textContent = t; }

  /* ---------- states ---------- */
  function render(n, animate) {
    stopSweep();
    state = n;
    const B = D[board];
    slide.dataset.state = board === '01' ? 'b01' : n;
    if (board === '01') {
      B.flags.forEach(f => setVerdict(f, true));
      msg('Board 01: 2 AOI alarms, both false alarms. Released back to the line.');
      route('go'); counts(); queue(); return;
    }
    if (n >= 1 && animate) { runSweep(); return; }
    B.flags.forEach(f => setVerdict(f, n >= 1));
    route(n >= 3 ? 'stop' : null);
    msg(['AOI image received. 6 alarms are waiting for the AI double-check.',
      'AI double-check done: 2 false alarms cleared, 3 defects, 1 not sure.',
      'The 4 areas that need a person are ready, with pictures.',
      'Board 02 sent to an inspector: 4 areas to check instead of 6.'][n]);
    counts(); queue();
  }
  function route(r) { const el = $('hmi-route'); el.classList.toggle('go', r === 'go'); el.classList.toggle('stop', r === 'stop'); }

  function runSweep() {
    const F = D['02'].flags;
    F.forEach(f => setVerdict(f, false)); route(null); counts();
    let k = 0;
    slide.classList.add('sweeping');
    const stepOne = () => {
      if (k > 0) setVerdict(F[k - 1], true);
      if (k >= F.length) { stopSweep(); render(1, false); return; }
      const f = F[k];
      setVerdict(f, 'checking');
      scan.style.left = f.box[0] * 100 + '%'; scan.style.top = f.box[1] * 100 + '%'; scan.style.width = f.box[2] * 100 + '%'; scan.style.height = f.box[3] * 100 + '%';
      msg(`AI double-check: alarm ${k + 1} of ${F.length}…`);
      k++;
      sweep = setTimeout(stepOne, 480);
    };
    stepOne();
  }
  function stopSweep() { if (sweep) { clearTimeout(sweep); sweep = null; } slide.classList.remove('sweeping'); }

  /* ---------- viewer: zoom to an alarm ---------- */
  function focus(id) {
    const f = D[board].flags.find(x => x.id === id);
    sel = f ? id : 0;
    boxes.querySelectorAll('.hb').forEach(b => b.classList.toggle('sel', +b.dataset.id === sel));
    list.querySelectorAll('li').forEach(li => li.classList.toggle('sel', +li.dataset.id === sel));
    if (!f) { pan.style.transform = ''; slide.classList.remove('zoomed'); return; }
    const cx = f.box[0] + f.box[2] / 2, cy = f.box[1] + f.box[3] / 2, z = 3.2;
    pan.style.transform = `translate(${(0.5 - cx * z) * 100}%, ${(0.5 - cy * z) * 100}%) scale(${z})`;
    slide.classList.add('zoomed');
  }
  $('hmi-fit').onclick = () => focus(0);
  function showBoard(b) { if (b === board) return; board = b; focus(0); build(); render(b === '01' ? 3 : (window.Deck ? window.Deck.step : 0), false); }

  /* ---------- zoom out of the station monitor (walkthrough → screen) ---------- */
  function zoomFromMonitor() {
    const W = window.WALK_DATA, a = W && W.holds[3] && W.holds[3].anchors;
    const hmi = slide.querySelector('.hmi');
    if (!a || !a.anc_screen_c0 || !hmi.animate) return;
    const p = [0, 1, 2, 3].map(i => a[`anc_screen_c${i}`]);
    const x0 = Math.min(...p.map(q => q[0])), x1 = Math.max(...p.map(q => q[0])), y0 = Math.min(...p.map(q => q[1])), y1 = Math.max(...p.map(q => q[1]));
    const sx = (x1 - x0) / 1920, sy = (y1 - y0) / 1080;
    hmi.animate([{ transform: `translate(${x0}px, ${y0}px) scale(${sx}, ${sy})`, opacity: .35, filter: 'brightness(1.6)' },
      { transform: 'none', opacity: 1, filter: 'none' }], { duration: 720, easing: 'cubic-bezier(.3,.1,.2,1)' });
    const bg = slide.querySelector('.hmi-bg');
    bg.style.transformOrigin = `${(x0 + x1) / 2}px ${(y0 + y1) / 2}px`;
    bg.animate([{ opacity: 1, transform: 'scale(1)' }, { opacity: 0, transform: `scale(${1 / sx})` }], { duration: 720, easing: 'cubic-bezier(.3,.1,.2,1)' });
  }

  H['s-hmi'] = {
    enter(prev) {
      board = '02'; focus(0); build(); render(0, false);
      if (!PRINT && prev >= 0 && window.Deck.slides[prev] && window.Deck.slides[prev].id === 's-walk') zoomFromMonitor();
    },
    leave() { stopSweep(); },
    step(n) {
      if (board !== '02') { board = '02'; focus(0); build(); }
      render(n, !PRINT && n === 1 && state === 0);
    },
    next() { if (sweep) { stopSweep(); render(1, false); return true; } return false; },
    key(e) {
      const k = e.key;
      if (/^[1-6]$/.test(k)) { focus(sel === +k ? 0 : +k); return true; }
      if (k === '0' || k === 'Escape' && sel) { focus(0); return true; }
      return false;
    },
    get state() { return state; }, get board() { return board; }
  };
  build(); render(0, false);
})();
