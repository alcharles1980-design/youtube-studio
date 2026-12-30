"""Every declared font is loaded before the first frame is measured or shot (30 Dec 2026, scene-builder review 4 finding 1: a browser loads a font only when a text
first uses it, so fit() measured a first frame in a fallback font: one title 95 px in one run, 100 px in another). Drives the real docfit.overfull and shoot.py
on a page that records, at its first render(), how many of its faces are loaded. Needs a browser; without one it says NOT RUN and checks only the call sites."""
import json, os, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE = ROOT / 'pipeline/render/engine'
for d in (ENGINE, ROOT / 'pipeline/render/scene'): sys.path.insert(0, str(d))
fails = []
# the call sites: every script that opens a film page loads its fonts right after goto (no browser needed)
for f in ('pipeline/render/engine/shoot.py', 'pipeline/qa/text_fit.py', 'pipeline/qa/legibility.py', 'pipeline/render/scene/docfit.py', 'pipeline/render/buffett_hook/shoot.py'):
    s = (ROOT / f).read_text()
    if 'pagefonts.load' not in s or 'document.fonts.ready' in s: fails.append(f'{f}: does not load the page fonts through pagefonts')

def no_browser():
    """-> why no browser can start here, or '' """
    try:
        from playwright.sync_api import sync_playwright
        if pathlib.Path('/opt/pw-browsers').is_dir(): os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
        with sync_playwright() as p: p.chromium.launch().close()
    except Exception as e: return str(e).splitlines()[0]
    return ''


why = no_browser()
if why:
    print(f'NOT RUN: no browser here ({why}): only the call sites were checked')
    for x in fails: print('FAIL:', x)
    sys.exit(1 if fails else 0)

import fonts, docfit
tmp = tempfile.TemporaryDirectory(); d = pathlib.Path(tmp.name); fonts.install(d)
# at its first draw the page counts the faces already loaded (no text has used one yet) and marks the document "too big" unless all are
PAGE = """<!doctype html><link href="fonts/fonts.css" rel="stylesheet">
<style>@font-face{font-family:'AntonT';src:url(fonts/%s)}</style><div id="fx"></div><script>window.TOTAL=1; let first;
function render(t){ if(first===undefined) first=[...document.fonts].filter(f=>f.status==='loaded').length;
 fx.innerHTML='<div data-doc '+(first<document.fonts.size?'data-over':'')+' data-n="'+first+'" style="width:400px;height:300px;background:#fff">x</div>'}</script>"""
(d / 'page.html').write_text(PAGE % 'Anton-Regular.ttf')
if docfit.overfull(d / 'page.html', [('doc', 0.0)]): fails.append('docfit measured the first frame before every declared font was loaded')

# shoot.py: a still of a page whose first frame is green only when every face was loaded at that draw
(d / 'shot.html').write_text((PAGE % 'Anton-Regular.ttf').replace("background:#fff", "background:'+(first<document.fonts.size?'red':'lime')+'"))
shoot = lambda page: subprocess.run([sys.executable, str(ENGINE / 'shoot.py'), str(page), str(d / 'out'), '--stills', '0'], capture_output=True, text=True, timeout=200)
r = shoot(d / 'shot.html')
if r.returncode: fails.append(f'shoot.py failed: {r.stderr[-300:]}')
else:
    px = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(d / 'out/still_0.0.jpg'), '-vf', 'format=rgb24,crop=1:1:100:100', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    if not (px[1] > 200 and px[0] < 80): fails.append(f'shoot.py shot the first frame before every declared font was loaded (pixel {list(px)})')

# a declared font that cannot load stops the run with a plain message: nothing is filmed or measured in a fallback
(d / 'bad.html').write_text(PAGE % 'Missing.ttf')
r = shoot(d / 'bad.html')
if not (r.returncode and 'FONT FAIL' in r.stderr and 'AntonT' in r.stderr and 'Traceback' not in r.stderr): fails.append(f'shoot.py did not stop plainly on a missing font (exit {r.returncode}): {r.stderr[-200:]}')
try: docfit.overfull(d / 'bad.html', [('doc', 0.0)]); fails.append('docfit measured a page whose font is missing')
except SystemExit as e:
    if 'FONT FAIL' not in str(e): fails.append(f'docfit: {e}')

# no fonts/fonts.css at all: no face is declared, so none "fails to load"; the run must still stop
bare = pathlib.Path(tmp.name) / 'bare'; bare.mkdir()
(bare / 'page.html').write_text('<!doctype html><link href="fonts/fonts.css" rel="stylesheet"><div style="font-family:Inter">x</div><script>window.TOTAL=1; function render(t){}</script>')
r = shoot(bare / 'page.html')
if not (r.returncode and 'FONT FAIL' in r.stderr and 'fonts.css' in r.stderr and 'Traceback' not in r.stderr): fails.append(f'shoot.py filmed a page whose fonts.css is missing (exit {r.returncode}): {r.stderr[-200:]}')

for x in fails: print('FAIL:', x)
print(f'{len(fails)} failure(s)' if fails else 'ok: page fonts are loaded before the first frame')
sys.exit(1 if fails else 0)
