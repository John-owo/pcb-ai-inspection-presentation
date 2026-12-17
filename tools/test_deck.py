"""Automated functional test of the delivered deck in real Microsoft Edge (headed or headless).

  tools/.venv/Scripts/python.exe tools/test_deck.py [deck_dir] [--headed]

Runs two passes:
  A) file://  — navigation, builds, overview, presenter window, Part C: staged 3D walkthrough (play / skip /
     back / no-video fallback), scripted inspection screen (steps, verdicts, zoom), routing view
  B) http://localhost (serve.ps1 started by this script, stopped at the end) — walkthrough over HTTP, and the
     legacy YOLO page (outside the talk) in LIVE mode: parity of live detections vs. recorded Python outputs.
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
    check('A3 slide 2 shows all at once: → goes on to slide 3', pg.evaluate('Deck.index') == 2 and pg.evaluate('Deck.step') == 0)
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
    check('A9 presenter window shows notes', 'Thank you for listening' in notes, notes[:60])
    pg.bring_to_front(); pg.keyboard.press('Home'); pg.wait_for_timeout(300)
    check('A10 presenter view follows navigation', 'Please Imagine this scene' in pv.evaluate('document.getElementById("pv-notes").innerText'))
    pv.close()

    # Part C: staged 3D walkthrough (js/walk.js)
    wi = pg.evaluate('Deck.slides.findIndex(s => s.id === "s-walk")')
    pg.evaluate(f'Deck.go({wi})'); pg.wait_for_timeout(1200)
    W = 'DeckHooks["s-walk"]'
    meta = pg.evaluate('(() => { const v = document.querySelector("#s-walk video"); return {rs: v.readyState, d: v.duration, w: v.videoWidth, err: v.error && v.error.code, img: document.querySelector("#s-walk img.hold").src.split("/").pop()}; })()')
    check('A11 walkthrough loads (video + first stop still)', meta['rs'] >= 1 and not meta['err'] and meta['img'] == 'hold_0.jpg', meta)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(400)
    playing = pg.evaluate(f'{W}.playing'); t = pg.evaluate('document.querySelector("#s-walk video").currentTime')
    pg.wait_for_function(f'!{W}.playing', timeout=12000)
    st = pg.evaluate(f'({{at: {W}.at, step: Deck.step, img: document.querySelector("#s-walk img.hold").src.split("/").pop(), calls: document.querySelectorAll("#s-walk .wc.on").length}})')
    check('A12 → plays the clip and holds at the next stop', playing and t > 0 and st['at'] == 1 and st['step'] == 1 and st['img'] == 'hold_1.jpg' and st['calls'] >= 1, {'played': playing, 't': round(t, 2), **st})
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(350); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(150)
    check('A13 → during a clip skips to its stop', pg.evaluate(f'{W}.at') == 2 and not pg.evaluate(f'{W}.playing') and pg.evaluate('Deck.step') == 2)
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(150)
    check('A14 ← jumps back one stop at once', pg.evaluate(f'{W}.at') == 1 and not pg.evaluate(f'{W}.playing'))
    pg.evaluate('(() => { const v = document.querySelector("#s-walk video"); v.removeAttribute("src"); v.load(); })()')
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    check('A15 without video the stops still advance (stills)', pg.evaluate(f'{W}.at') == 2 and pg.evaluate('document.querySelector("#s-walk img.hold").src').endswith('hold_2.jpg'))
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(1200)

    # Part C: inspection screen, scripted concept demo (js/hmi.js)
    hm = pg.evaluate('({id: Deck.slides[Deck.index].id, top: document.querySelector("#s-hmi .h-concept").innerText, fine: document.querySelector("#s-hmi .h-fine").innerText})')
    check('A16 → from the last stop opens the inspection screen, labelled as a simulated concept', hm['id'] == 's-hmi' and 'simulated' in hm['top'].lower() and 'no ai model' in hm['fine'].lower(), hm)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(3600)
    v = pg.evaluate('["false","defect","unsure"].map(c => document.querySelectorAll("#hmi-list li." + c).length)')
    check('A17 AI review: 2 false alarms, 3 defects, 1 not sure', v == [2, 3, 1] and pg.evaluate('DeckHooks["s-hmi"].state') == 1, v)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(500)
    tiles = pg.evaluate('[...document.querySelectorAll("#s-hmi .tiles figure b")].map(b => b.innerText)')
    check('A18 evidence for the inspector: 4 close-ups', len(tiles) == 4 and pg.evaluate('getComputedStyle(document.querySelector("#s-hmi .ev")).display') == 'block', tiles)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(400)
    check('A19 route: board 02 to an inspector', pg.evaluate('document.getElementById("hmi-route").classList.contains("stop")') and '4 areas' in pg.evaluate('document.getElementById("hmi-msg").innerText'))
    pg.keyboard.press('4'); pg.wait_for_timeout(700)
    z = pg.evaluate('document.getElementById("s-hmi").classList.contains("zoomed")')
    pg.keyboard.press('0'); pg.wait_for_timeout(200)
    check('A20 keys 4 / 0 zoom to an alarm and back', z and not pg.evaluate('document.getElementById("s-hmi").classList.contains("zoomed")'))
    pg.screenshot(path=str(root / 'output' / 'test_hmi.png'))

    # Part C: back on the line (plays on entry)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(1500)
    R = 'DeckHooks["s-route"]'
    pg.wait_for_function(f'!{R}.playing', timeout=15000)
    check('A21 routing view plays on entry and ends with 3 labels', pg.evaluate('Deck.slides[Deck.index].id') == 's-route' and pg.evaluate(f'{R}.at') == 1 and pg.evaluate('document.querySelectorAll("#s-route .wc.on").length') == 3)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(300)
    check('A22 → then goes on to D (benefits)', pg.evaluate('Deck.slides[Deck.index].id') == 's-d1')
    check('A23 no JS errors on file://', not [e for e in errs if 'ERR_FILE_NOT_FOUND' not in e], errs[:3])
    file_404 = [e for e in errs if 'ERR_FILE_NOT_FOUND' in e]
    check('A24 no missing files on file://', not file_404, file_404[:3])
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
        pg.goto(f'http://localhost:{port}/index.html#{wi + 1}')
        pg.wait_for_function('window.Deck && document.querySelector("#s-walk video").readyState >= 1', timeout=30000)
        pg.wait_for_timeout(1000); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(500)
        was = pg.evaluate('DeckHooks["s-walk"].playing')
        pg.wait_for_function('!DeckHooks["s-walk"].playing', timeout=12000)
        check('B1 walkthrough clip plays and seeks over localhost', was and pg.evaluate('DeckHooks["s-walk"].at') == 1)
        # legacy real-model demo (kept outside the talk): live inference still matches the recorded Python outputs
        pg.goto(f'http://localhost:{port}/yolo_demo_legacy.html')
        pg.wait_for_function('window.DemoAPI && DemoAPI.engine !== "pending"', timeout=60000)
        check('B2 legacy YOLO page: live engine starts on localhost', pg.evaluate('DemoAPI.engine') == 'live', pg.evaluate('DemoAPI.engine'))
        data = pg.evaluate('window.DEMO_DATA')
        for k, s in enumerate(data['samples']):
            pg.keyboard.press(str(k + 1)); pg.keyboard.press('Enter')
            pg.wait_for_function('window.DEMO_LAST && window.DEMO_LAST.i === %d' % k, timeout=30000)
            pg.wait_for_timeout(200)
            last = pg.evaluate('window.DEMO_LAST')
            rec = s['recorded']['detections']
            matched = sum(1 for r in rec if any(d['label'] == r['label'] and iou(d['box'], r['box']) > 0.9 and abs(d['score'] - r['score']) < 0.03 for d in last['dets']))
            ok = last['mode'] == 'live' and len(last['dets']) == len(rec) and matched == len(rec)
            check(f'B{k + 3} legacy live inference {s["file"]}: parity with Python recorded output', ok,
                  f'live {len(last["dets"])} dets in {last["ms"]:.0f} ms, recorded {len(rec)}, matched {matched}')
        check('B7 no JS errors on localhost', not errs2, errs2[:3])
    finally:
        srv.terminate()
    b.close()

(root / 'docs' / 'test_results.json').write_text(json.dumps({'deck': str(deck), 'date': time.strftime('%Y-%m-%d %H:%M'), 'results': results}, indent=1), encoding='utf-8')
print(f"{sum(r['ok'] for r in results)}/{len(results)} checks passed")
