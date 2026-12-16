import sys; sys.stdout.reconfigure(encoding="utf-8")
"""Render every slide of the deck to PNG, build a contact sheet and a PDF backup.

Usage (from the project root):
  tools/.venv/Scripts/python.exe tools/shoot.py [deck_dir] [out_dir] [--only 3,5]

Uses the locally installed Microsoft Edge through Playwright (no browser download).
Default: each slide is opened as  index.html?print&slide=N  (white print look, all builds shown).
--line: each slide is shot in the presented look (blueprint production line, index.html#N),
        with all builds revealed and entrance animations finished. This is the PDF backup.
"""
import sys, pathlib, time
from playwright.sync_api import sync_playwright
from PIL import Image

root = pathlib.Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith('--')]
deck = pathlib.Path(args[0]).resolve() if args else root / 'presentation'
out = pathlib.Path(args[1]).resolve() if len(args) > 1 else root / 'output' / 'stills'
only = None
LINE = '--line' in sys.argv
WAIT = float(next((a.split('=')[1] for a in sys.argv if a.startswith('--wait=')), '7'))
if LINE and len(args) < 2:
    out = root / 'output' / 'stills_line'
if '--only' in sys.argv:
    only = {int(x) for x in sys.argv[sys.argv.index('--only') + 1].split(',')}
out.mkdir(parents=True, exist_ok=True)
url0 = (deck / 'index.html').as_uri()

errors = []
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True)
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
    pg.on('console', lambda m: m.type == 'error' and errors.append(m.text))
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto(url0 + ('#1' if LINE else '?print&slide=1'))
    pg.wait_for_function('document.fonts.status === "loaded"')
    n = pg.evaluate('document.querySelectorAll("#world > .slide").length')
    files = []
    for i in range(1, n + 1):
        f = out / f'slide_{i:02d}.png'
        files.append(f)
        if only and i not in only:
            continue
        if LINE:
            pg.goto('about:blank')           # fresh load: the camera starts at this station
            pg.goto(url0 + f'#{i}')
        else:
            pg.goto(url0 + f'?print&slide={i}')
        pg.wait_for_function('document.fonts.status === "loaded"')
        pg.evaluate('Promise.all(Array.from(document.images).filter(i=>!i.complete).map(i=>new Promise(r=>{i.onload=i.onerror=r})))')
        if LINE:
            pg.evaluate(f'window.Deck.go({i - 1}, "max")')
            pg.mouse.move(1919, 1079)
            time.sleep(WAIT)                 # camera move, builds and entrance animations
        else:
            time.sleep(0.35)
        broken = pg.evaluate('''Array.from(document.querySelectorAll('.slide.active img')).filter(i=>i.offsetParent!==null && !(i.complete && i.naturalWidth>0)).map(i=>i.getAttribute('src'))''')
        if broken:
            errors.append(f'slide {i}: broken images {broken}')
        pg.screenshot(path=str(f))
    b.close()

if not only:
    ims = [Image.open(f).convert('RGB') for f in files]
    cols = 4; tw, th = 480, 270
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 12, rows * th + (rows + 1) * 12), (20, 24, 28))
    for k, im in enumerate(ims):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (12 + (k % cols) * (tw + 12), 12 + (k // cols) * (th + 12)))
    sheet.save(out.parent / ('contact_sheet_line.jpg' if LINE else 'contact_sheet.jpg'), quality=88)
    pdf = out.parent / ('AI_Powered_PCB_Visual_Inspection_backup.pdf' if LINE else 'AI_Powered_PCB_Visual_Inspection_print.pdf')
    ims[0].save(pdf, save_all=True, append_images=ims[1:], resolution=144.0)
    print('pdf', pdf)
print('slides rendered:', len(files))
errs = sorted(set(errors))
print('errors:', errs if errs else 'none')
