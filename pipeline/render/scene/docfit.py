"""Is every line of each document graphic inside its frame on the built page? Measured in the browser that films it, never guessed from a line count:
page2.html (fitDoc) shrinks a document until it fits and marks one that cannot (data-over). build_scenes.py calls this; it stops the build on a mark."""
import os, pathlib, sys

def overfull(page, shown):
    """shown: [(picture key, a page time at which its document is up)] -> the keys whose document does not fit"""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'engine')); import heavylock; heavylock.acquire('scene docfit')      # Q12
    keys = ', '.join(k for k, _ in shown)
    cannot = f'SCENE BUILD FAIL: a document graphic has to be measured in a browser ({keys}), and this Python cannot start one: run it with the Python that films (bash scripts/setup_render_env.sh). '
    try: from playwright.sync_api import sync_playwright
    except ImportError as e: sys.exit(cannot + str(e))
    if pathlib.Path('/opt/pw-browsers').is_dir(): os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
    out = []
    with sync_playwright() as p:
        try: b = p.chromium.launch(args=['--disable-lcd-text'])      # as engine/shoot.py films (BROWSER_PIN; importing shoot.py would run it)
        except Exception as e: sys.exit(cannot + str(e).splitlines()[0])
        pg = b.new_page(viewport={'width': 1920, 'height': 1080}); pg.goto(pathlib.Path(page).resolve().as_uri())
        for key, t in shown:
            pg.evaluate(f'render({t})'); pg.evaluate('document.fonts.ready'); pg.evaluate(f'render({t})')      # the second draw measures with the fonts in
            if pg.evaluate("document.querySelectorAll('#fx [data-doc][data-over]').length"): out.append(key)
        b.close()
    return out
