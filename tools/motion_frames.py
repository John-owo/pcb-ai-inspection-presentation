"""Capture frames in the middle of transitions and slide choreography (real Edge, real timing)
and build a labelled contact sheet for visual review.

  tools/.venv/Scripts/python.exe tools/motion_frames.py [deck_dir] [out.jpg]
"""
import sys, pathlib, time
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

root = pathlib.Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith('--')]
deck = pathlib.Path(args[0]).resolve() if args else root / 'presentation'
out = pathlib.Path(args[1]).resolve() if len(args) > 1 else root / 'output' / 'motion_frames.jpg'

# (label, slide to start on (1-based), keys to press, [capture times in s after the key press])
SHOTS = [
    ('Title intro', 1, None, [0.25, 0.7, 1.3, 2.4]),
    ('Wipe 1→2', 1, 'ArrowRight', [0.3, 0.5, 1.2, 2.6]),
    ('Chapter bumper 4→5', 4, 'ArrowRight', [0.25, 0.7, 1.3, 2.4]),
    ('Flow draws 5', 5, None, [0.5, 1.0, 1.6, 2.6]),
    ('Solution 9 annotates', 9, None, [0.6, 1.2, 1.9, 3.0]),
    ('Queue scan 14', 14, None, [0.9, 1.4, 1.9, 3.2]),
    ('Count-up 16', 16, None, [0.6, 1.0, 1.4, 2.8]),
    ('Escape 8 + step', 8, 'ArrowRight', [0.2, 0.4, 0.8, 1.2]),
    ('D1 13 lock-on', 13, None, [0.6, 1.2, 1.9, 2.8]),
    ('Conclusion 21', 21, None, [0.4, 0.9, 1.5, 2.6]),
]
if '--only-new' in sys.argv:
    SHOTS = [x for x in SHOTS if x[1] in (9, 13, 21)]
tw, th = 480, 270
rows = []
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge')
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    url = (deck / 'index.html').as_uri()
    for label, start, key, times in SHOTS:
        pg.goto(url + f'#{start}')
        pg.wait_for_function('window.Deck && document.fonts.status === "loaded"')
        pg.wait_for_timeout(200)
        if key is None:
            # replay the entrance of the current slide as if arriving from the previous one
            pg.evaluate(f'Deck.go({start - 2}, "max"); ')
            pg.wait_for_timeout(1700)
            pg.keyboard.press('ArrowRight') if start > 1 else pg.evaluate('location.reload()')
            if start == 1:
                pg.wait_for_function('window.Deck && document.fonts.status === "loaded"')
        else:
            pg.wait_for_timeout(3000)
            pg.keyboard.press(key)
        t0 = time.perf_counter()
        frames = []
        for t in times:
            dt = t - (time.perf_counter() - t0)
            if dt > 0: time.sleep(dt)
            frames.append((t, Image.open(__import__('io').BytesIO(pg.screenshot())).convert('RGB').resize((tw, th))))
        rows.append((label, frames))
    b.close()

sheet = Image.new('RGB', (12 + 4 * (tw + 12), 12 + len(rows) * (th + 40)), (24, 26, 28))
d = ImageDraw.Draw(sheet)
for r, (label, frames) in enumerate(rows):
    y = 12 + r * (th + 40)
    for c, (t, im) in enumerate(frames):
        x = 12 + c * (tw + 12)
        sheet.paste(im, (x, y + 28))
        d.text((x, y + 8), f'{label}  t={t:.2f}s', fill=(255, 196, 0))
out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(out, quality=85)
print('saved', out)
