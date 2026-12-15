"""Automated functional test of the delivered deck in real Microsoft Edge (headed or headless).

  tools/.venv/Scripts/python.exe tools/test_deck.py [deck_dir] [--headed]

Runs two passes:
  A) file://  — navigation, builds, overview, presenter window, video playback/restart, demo in RECORDED mode
  B) http://localhost (serve.ps1 started by this script, stopped at the end) — demo in LIVE mode on all samples,
     parity of live detections vs. recorded Python outputs.
Prints a PASS/FAIL line per check and writes docs/test_results.json.
"""
import sys, json, time, pathlib, subprocess, socket
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith('--')]
deck = pathlib.Path(args[0]).resolve() if args else root / 'output' / 'deck'
HEADED = '--headed' in sys.argv
results = []
def check(name, ok, detail=''):
    results.append({'check': name, 'ok': bool(ok), 'detail': str(detail)})
    print(('PASS ' if ok else 'FAIL ') + name + (f'  — {detail}' if detail else ''))

def iou(a, b):
    x1, y1, x2, y2 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    i = max(0, x2 - x1) * max(0, y2 - y1)
    return i / ((a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - i + 1e-9)

with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=not HEADED, args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 1920, 'height': 1080})
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))

    # ---------- A: file:// ----------
    pg.goto((deck / 'index.html').as_uri())
    pg.wait_for_function('window.Deck && document.fonts.status === "loaded"')
    n = pg.evaluate('Deck.slides.length')
    check('A1 deck loads from file://', n >= 23, f'{n} slides')
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    check('A2 → goes to slide 2', pg.evaluate('Deck.index') == 1)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    check('A3 build step on slide 2 (stays, reveals)', pg.evaluate('Deck.index') == 1 and pg.evaluate('Deck.step') == 1)
    pg.keyboard.press('ArrowLeft'); pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(200)
    check('A4 ← back to slide 1', pg.evaluate('Deck.index') == 0)
    pg.keyboard.type('15'); pg.keyboard.press('g'); pg.wait_for_timeout(200)
    check('A5 "15 G" jumps to slide 15', pg.evaluate('Deck.index') == 14)
    pg.keyboard.press('End'); pg.wait_for_timeout(200)
    check('A6 End → last core slide (Thank you)', pg.evaluate('Deck.slides[Deck.index].id') == 's-thanks')
    pg.keyboard.press('o'); pg.wait_for_timeout(400)
    thumbs = pg.evaluate('document.querySelectorAll("#overview .thumb").length')
    pg.keyboard.press('Escape')
    check('A7 overview grid', thumbs == n, f'{thumbs} thumbs')
    hidden = pg.evaluate('getComputedStyle(document.querySelector(".slide.active aside.notes")).display')
    check('A8 speaker notes hidden from audience', hidden == 'none')
    with pg.expect_popup() as pop:
        pg.keyboard.press('p')
    pv = pop.value; pv.wait_for_timeout(500)
    notes = pv.evaluate('document.getElementById("pv-notes").innerText')
    check('A9 presenter window shows notes', 'Thank you for your time' in notes, notes[:60])
    pg.bring_to_front(); pg.keyboard.press('Home'); pg.wait_for_timeout(300)
    check('A10 presenter view follows navigation', 'Please Imagine this scene' in pv.evaluate('document.getElementById("pv-notes").innerText'))
    pv.close()

    # video
    vi = pg.evaluate('Deck.slides.findIndex(s => s.id === "s-video")')
    pg.evaluate(f'Deck.go({vi})'); pg.wait_for_timeout(500)
    meta = pg.evaluate('(() => { const v = document.getElementById("wf-video"); return {rs: v.readyState, d: v.duration, w: v.videoWidth, h: v.videoHeight, err: v.error && v.error.code}; })()')
    check('A11 video loads', meta['rs'] >= 1 and not meta['err'], meta)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(2500)
    t1 = pg.evaluate('document.getElementById("wf-video").currentTime')
    check('A12 Enter plays video', t1 > 1.0, f't={t1:.2f}s')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    paused = pg.evaluate('document.getElementById("wf-video").paused')
    check('A13 Enter pauses', paused)
    pg.keyboard.press('r'); pg.wait_for_timeout(800)
    t2 = pg.evaluate('document.getElementById("wf-video").currentTime')
    check('A14 R restarts from start', 0 < t2 < 1.5, f't={t2:.2f}s')
    pg.evaluate('(() => { const v = document.getElementById("wf-video"); v.currentTime = v.duration - 0.3; })()'); pg.wait_for_timeout(1500)
    check('A15 video reaches end state', pg.evaluate('document.getElementById("s-video").classList.contains("ended")'))
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    check('A16 → after end goes to next slide', pg.evaluate('Deck.slides[Deck.index].id') == 's-ai')

    # demo recorded
    di = pg.evaluate('Deck.slides.findIndex(s => s.id === "s-demo")')
    pg.evaluate(f'Deck.go({di})'); pg.wait_for_timeout(500)
    pg.keyboard.press('2'); pg.keyboard.press('Enter'); pg.wait_for_timeout(1500)
    last = pg.evaluate('window.DEMO_LAST')
    mode = pg.evaluate('document.getElementById("demo-mode").innerText')
    check('A17 demo works from file:// in RECORDED mode (labelled)', last and last['mode'] == 'recorded' and 'RECORDED' in mode.upper(), f'{mode} · {len(last["dets"]) if last else "-"} dets')
    pg.screenshot(path=str(root / 'output' / 'test_demo_recorded.png'))
    check('A18 no JS errors on file://', not [e for e in errs if 'ERR_FILE_NOT_FOUND' not in e], errs[:3])
    file_404 = [e for e in errs if 'ERR_FILE_NOT_FOUND' in e]
    check('A19 no missing files on file://', not file_404, file_404[:3])
    pg.close()

    # ---------- B: localhost live ----------
    port = 8781
    srv = subprocess.Popen(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(deck / 'serve.ps1'), '-Port', str(port), '-NoBrowser'],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try: socket.create_connection(('localhost', port), 0.2).close(); break
            except OSError: time.sleep(0.2)
        pg = ctx.new_page(); errs2 = []
        pg.on('pageerror', lambda e: errs2.append(str(e)))
        pg.on('console', lambda m: m.type == 'error' and errs2.append(m.text))
        pg.goto(f'http://localhost:{port}/index.html#{di + 1}')
        pg.wait_for_function('window.DemoAPI && DemoAPI.engine !== "pending"', timeout=60000)
        check('B1 live engine starts on localhost', pg.evaluate('DemoAPI.engine') == 'live', pg.evaluate('DemoAPI.engine'))
        data = pg.evaluate('window.DEMO_DATA')
        for k, s in enumerate(data['samples']):
            pg.keyboard.press(str(k + 1)); pg.keyboard.press('Enter')
            pg.wait_for_function('window.DEMO_LAST && window.DEMO_LAST.i === %d' % k, timeout=30000)
            pg.wait_for_timeout(200)
            last = pg.evaluate('window.DEMO_LAST')
            rec = s['recorded']['detections']
            matched = sum(1 for r in rec if any(d['label'] == r['label'] and iou(d['box'], r['box']) > 0.9 and abs(d['score'] - r['score']) < 0.03 for d in last['dets']))
            ok = last['mode'] == 'live' and len(last['dets']) == len(rec) and matched == len(rec)
            check(f'B{k + 2} live inference {s["file"]}: parity with Python recorded output', ok,
                  f'live {len(last["dets"])} dets in {last["ms"]:.0f} ms, recorded {len(rec)}, matched {matched}')
            if k == 1: pg.screenshot(path=str(root / 'output' / 'test_demo_live.png'))
        vi_ok = pg.evaluate('(async () => { Deck.go(Deck.slides.findIndex(s => s.id === "s-video")); const v = document.getElementById("wf-video"); await v.play(); await new Promise(r => setTimeout(r, 1500)); const t = v.currentTime; v.currentTime = 0; await new Promise(r => setTimeout(r, 400)); return [t, v.currentTime]; })()')
        check('B6 video plays & seeks over localhost (range requests)', vi_ok[0] > 0.8 and vi_ok[1] < 0.8, vi_ok)
        check('B7 no JS errors on localhost', not errs2, errs2[:3])
    finally:
        srv.terminate()
    b.close()

(root / 'docs' / 'test_results.json').write_text(json.dumps({'deck': str(deck), 'date': time.strftime('%Y-%m-%d %H:%M'), 'results': results}, indent=1), encoding='utf-8')
print(f"{sum(r['ok'] for r in results)}/{len(results)} checks passed")
