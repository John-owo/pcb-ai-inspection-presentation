/* Live demo slide: real YOLO inference in the browser (onnxruntime-web, WASM, CPU).
 * - Served over http://localhost (start_presentation.bat)  → LIVE mode, real inference on each click.
 * - Opened from file:// or if the engine fails              → RECORDED mode: real outputs of the same
 *   model saved earlier by demo/model/infer_onnx.py, clearly labelled as recorded.
 * Pre/post-processing mirrors demo/model/infer_onnx.py (see demo/model/preprocess_spec.md). */
(function () {
  'use strict';
  const D = window.DEMO_DATA;
  const H = (window.DeckHooks = window.DeckHooks || {});
  const $ = id => document.getElementById(id);
  if (!$('s-demo')) return;
  if (!D) { $('demo-mode').textContent = 'Demo data missing'; return; }

  const SIZE = 640, PAD = 114;
  let session = null, engine = 'pending', sel = 1, showGT = false, last = null, busy = false;
  const imgs = {};

  /* ---------- UI scaffolding ---------- */
  const picker = $('demo-picker');
  D.samples.forEach((s, i) => {
    const b = document.createElement('button'); b.className = 'pick'; b.type = 'button';
    b.innerHTML = `<img src="${D.base}${s.file}" alt=""><span><b>${i + 1}</b>${s.title}</span>`;
    b.onclick = () => choose(i, true);
    picker.appendChild(b);
    const im = new Image(); im.src = D.base + s.file; imgs[i] = im;
  });
  const hint = document.createElement('div'); hint.className = 'hint';
  hint.innerHTML = 'Keys: <kbd>1</kbd>–<kbd>4</kbd> choose a board, <kbd>Enter</kbd> runs, <kbd>C</kbd> clears, <kbd>T</kbd> shows the dataset’s own labels';
  picker.appendChild(hint);
  $('demo-run').onclick = () => run();
  $('demo-clear').onclick = () => clear();
  $('demo-fine').innerHTML = D.fine;

  function setMode() {
    const m = $('demo-mode');
    if (engine === 'live') { m.className = 'mode live'; m.textContent = 'Live AI inference in this browser'; }
    else if (engine === 'recorded') { m.className = 'mode rec'; m.textContent = 'Recorded output of the real model'; }
    else { m.className = 'mode idle'; m.textContent = 'Starting the AI engine'; }
  }

  /* ---------- engine ---------- */
  async function initEngine() {
    if (session || engine === 'recorded') return;
    if (!/^https?:$/.test(location.protocol) || !window.ort) { engine = 'recorded'; setMode(); return; }
    try {
      ort.env.wasm.numThreads = 1;
      ort.env.wasm.wasmPaths = new URL('vendor/ort/', location.href).href;
      session = await ort.InferenceSession.create(D.model, { executionProviders: ['wasm'], graphOptimizationLevel: 'all' });
      // warm-up on a blank tensor so the first visible run is not slow
      const z = new ort.Tensor('float32', new Float32Array(3 * SIZE * SIZE), [1, 3, SIZE, SIZE]);
      await session.run({ [session.inputNames[0]]: z });
      engine = 'live';
    } catch (e) { console.warn('ONNX Runtime unavailable, using recorded outputs:', e); engine = 'recorded'; }
    setMode();
  }

  /* ---------- pre / post processing (mirror of infer_onnx.py) ---------- */
  function preprocess(im) {
    const w = im.naturalWidth, h = im.naturalHeight;
    const r = Math.min(SIZE / h, SIZE / w);
    const nw = Math.round(w * r), nh = Math.round(h * r);
    const left = Math.round((SIZE - nw) / 2 - 0.1), top = Math.round((SIZE - nh) / 2 - 0.1);
    const c = document.createElement('canvas'); c.width = SIZE; c.height = SIZE;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.fillStyle = `rgb(${PAD},${PAD},${PAD})`; g.fillRect(0, 0, SIZE, SIZE);
    g.imageSmoothingQuality = 'medium';
    g.drawImage(im, left, top, nw, nh);
    const px = g.getImageData(0, 0, SIZE, SIZE).data, n = SIZE * SIZE;
    const x = new Float32Array(3 * n);
    for (let i = 0; i < n; i++) { x[i] = px[i * 4] / 255; x[n + i] = px[i * 4 + 1] / 255; x[2 * n + i] = px[i * 4 + 2] / 255; }
    return { x, meta: { r, left, top, w, h } };
  }
  function iou(a, b) {
    const x1 = Math.max(a[0], b[0]), y1 = Math.max(a[1], b[1]), x2 = Math.min(a[2], b[2]), y2 = Math.min(a[3], b[3]);
    const inter = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter + 1e-9);
  }
  function postprocess(data, dims, meta) {
    const C = dims[1], N = dims[2], nc = C - 4, cand = [];
    for (let j = 0; j < N; j++) {
      let best = -1, bs = -Infinity;
      for (let k = 0; k < nc; k++) { const s = data[(4 + k) * N + j]; if (s > bs) { bs = s; best = k; } }
      if (bs > D.conf) {
        const cx = data[j], cy = data[N + j], w = data[2 * N + j], h = data[3 * N + j];
        cand.push({ c: best, s: bs, b: [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2] });
      }
    }
    const out = [];
    for (let c = 0; c < nc; c++) {
      let list = cand.filter(d => d.c === c).sort((a, b) => b.s - a.s);
      while (list.length) { const d = list.shift(); out.push(d); list = list.filter(o => iou(d.b, o.b) <= D.iou); }
    }
    out.sort((a, b) => b.s - a.s);
    const { r, left, top, w, h } = meta, cl = (v, m) => Math.min(Math.max(v, 0), m);
    return out.slice(0, 300).map(d => ({ cls: d.c, label: D.classes[d.c], score: d.s,
      box: [cl((d.b[0] - left) / r, w), cl((d.b[1] - top) / r, h), cl((d.b[2] - left) / r, w), cl((d.b[3] - top) / r, h)] }));
  }

  /* ---------- drawing ---------- */
  const cv = $('demo-canvas'), g = cv.getContext('2d');
  function draw() {
    g.clearRect(0, 0, cv.width, cv.height);
    if (!last) return;
    const s = D.samples[last.i], k = cv.width / s.width;
    if (showGT && s.gt) {
      g.setLineDash([10, 8]); g.lineWidth = 3; g.strokeStyle = 'rgba(232,238,242,.9)';
      s.gt.forEach(b => g.strokeRect(b.box[0] * k - 6, b.box[1] * k - 6, (b.box[2] - b.box[0]) * k + 12, (b.box[3] - b.box[1]) * k + 12));
      g.setLineDash([]);
    }
    last.dets.forEach(d => {
      const [x1, y1, x2, y2] = d.box.map(v => v * k);
      const pad = 6, X = x1 - pad, Y = y1 - pad, W = x2 - x1 + 2 * pad, Hh = y2 - y1 + 2 * pad, arm = Math.min(26, W / 2, Hh / 2);
      g.strokeStyle = '#FF5E52'; g.lineWidth = 5;
      g.beginPath();
      [[X, Y, 1, 1], [X + W, Y, -1, 1], [X, Y + Hh, 1, -1], [X + W, Y + Hh, -1, -1]].forEach(([x, y, sx, sy]) => { g.moveTo(x + sx * arm, y); g.lineTo(x, y); g.lineTo(x, y + sy * arm); });
      g.stroke();
      g.lineWidth = 1.5; g.strokeStyle = 'rgba(255,94,82,.5)'; g.strokeRect(X, Y, W, Hh);
      const t = `${d.label} ${d.score.toFixed(2)}`;
      g.font = '500 30px "JetBrains Mono", monospace';
      const tw = g.measureText(t).width + 16, ty = Y - 42 < 0 ? Y + Hh + 4 : Y - 42, tx = Math.min(Math.max(0, X), cv.width - tw);
      g.fillStyle = '#FF5E52'; g.fillRect(tx, ty, tw, 38);
      g.fillStyle = '#0B1620'; g.fillText(t, tx + 8, ty + 29);
    });
  }
  function renderResult() {
    const st = $('demo-status'), dl = $('demo-dets'), meta = $('demo-meta');
    if (!last) { st.innerHTML = '<span class="muted" style="font-size:24px">No result yet</span>'; dl.innerHTML = ''; meta.innerHTML = ''; return; }
    const n = last.dets.length;
    st.innerHTML = n
      ? `<span class="lamp wait">Review required</span><div class="sub">${n} possible defect${n > 1 ? 's' : ''} marked. The board goes to a human inspector.</div>`
      : `<span class="lamp go">No defect detected</span><div class="sub">The board moves on to the next stage. Existing checks stay on.</div>`;
    const rows = last.dets.slice(0, 7).map(d => `<div class="det"><span>${D.labels[d.label] || d.label}</span><span class="sc">${d.score.toFixed(2)}</span></div>`);
    if (n > 7) rows.push(`<div class="det more">+ ${n - 7} more</div>`);
    dl.innerHTML = n ? '<div class="lab">Detected, with the model’s score (0–1)</div>' + rows.join('') : '';
    const s = D.samples[last.i];
    meta.innerHTML = (last.mode === 'live'
      ? `<b>Live</b>: ONNX Runtime Web on this computer’s CPU, ${last.ms.toFixed(0)} ms`
      : `<b>Recorded</b> earlier with the same model (ONNX Runtime, Python, CPU, ${s.recorded.latency_ms} ms)`) +
      `<br>${D.modelName}, score threshold ${D.conf}, image ${s.file}` + (showGT ? `<br>Dashed white boxes: the dataset’s own labels (${(s.gt || []).length})` : '');
  }

  /* ---------- actions ---------- */
  function choose(i, user) {
    if (busy) return;
    sel = i; last = null;
    picker.querySelectorAll('.pick').forEach((p, k) => p.classList.toggle('on', k === i));
    const im = $('demo-img'); im.src = D.base + D.samples[i].file; im.style.display = 'block'; $('demo-empty').style.display = 'none';
    draw(); renderResult();
    if (user) initEngine();
  }
  async function run() {
    if (busy) return;
    busy = true;
    const view = $('demo-view'); view.classList.add('running'); last = null; draw(); renderResult();
    const t0 = performance.now();
    await initEngine();
    let res;
    try {
      if (engine === 'live') {
        const im = imgs[sel]; if (!im.complete) await new Promise(r => { im.onload = im.onerror = r; });
        const { x, meta } = preprocess(im);
        const t1 = performance.now();
        const out = await session.run({ [session.inputNames[0]]: new ort.Tensor('float32', x, [1, 3, SIZE, SIZE]) });
        const o = out[session.outputNames[0]];
        const dets = postprocess(o.data, o.dims, meta);
        res = { i: sel, dets, mode: 'live', ms: performance.now() - t1 };
      } else {
        res = { i: sel, dets: D.samples[sel].recorded.detections, mode: 'recorded', ms: D.samples[sel].recorded.latency_ms };
      }
    } catch (e) {
      console.error(e); engine = 'recorded'; setMode();
      res = { i: sel, dets: D.samples[sel].recorded.detections, mode: 'recorded', ms: D.samples[sel].recorded.latency_ms };
    }
    const wait = 650 - (performance.now() - t0);   // keep the scan line visible briefly; latency shown is the real one
    if (wait > 0) await new Promise(r => setTimeout(r, wait));
    view.classList.remove('running');
    last = res; draw(); renderResult(); busy = false;
    window.DEMO_LAST = res;   // for automated tests
  }
  function clear() { if (busy) return; last = null; draw(); renderResult(); }

  H['s-demo'] = {
    enter() {
      if (document.body.classList.contains('print')) {   // PDF backup: show a recorded result statically
        engine = 'recorded'; setMode(); choose(1, false);
        last = { i: 1, dets: D.samples[1].recorded.detections, mode: 'recorded', ms: D.samples[1].recorded.latency_ms };
        draw(); renderResult(); return;
      }
      setMode(); if (!last) choose(sel, false); initEngine();
    },
    key(e) {
      const k = e.key;
      if (/^[1-9]$/.test(k) && +k <= D.samples.length) { choose(+k - 1, true); return true; }
      if (k === 'Enter') { run(); return true; }
      if (k === 'c' || k === 'C') { clear(); return true; }
      if (k === 't' || k === 'T') { showGT = !showGT; draw(); renderResult(); return true; }
      return false;
    }
  };
  window.DemoAPI = { run, choose, clear, get engine() { return engine; }, get last() { return last; } };
  setMode();
})();
