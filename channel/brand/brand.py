"""Capital Unwrapped brand kit (locked 12 Dec 2026).

python channel/brand/brand.py kit OUTDIR             -> icon, banner, logos, watermark PNGs
python channel/brand/brand.py thumb "LEAD" "KEY WORDS" FACE OUT.png
    FACE = 1-15 (01 calm ... 13 shocked ... 15 angry; see channel/character/analyst.py)
Renders HTML with headless Chromium (playwright) and the Anton font from Google Fonts.
"""
import asyncio, html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'character'))
from analyst import analyst, LOCKED, FACES  # noqa: E402

INK, RED, YEL, PAPER = '#121212', '#C8322A', '#FFD23F', '#F7F5F0'
FONT = '<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@600&display=swap" rel="stylesheet">'
BASE = '<style>html,body{margin:0;background:transparent}*{box-sizing:border-box}</style>'

def face(n, size):
    return analyst(FACES[n - 1], s=size, **LOCKED)

def logo(scale=1.0):
    s = scale
    return (f'<div style="display:inline-flex;flex-direction:column;align-items:stretch">'
            f'<span style="background:{INK};color:#fff;font-family:Anton,sans-serif;font-size:{80*s:.0f}px;line-height:1.15;padding:{4*s:.0f}px {30*s:.0f}px;letter-spacing:{2*s:.1f}px;text-align:center">CAPITAL</span>'
            f'<span style="background:{RED};color:#fff;font-family:Anton,sans-serif;font-size:{40*s:.0f}px;line-height:1.3;padding:{3*s:.0f}px {30*s:.0f}px;letter-spacing:{12*s:.1f}px;text-align:center;padding-left:{42*s:.0f}px">UNWRAPPED</span></div>')

def icon_html(size, square=True):
    r = '0' if square else '50%'
    return (f'<div style="width:{size}px;height:{size}px;border-radius:{r};background:{INK};display:flex;align-items:center;justify-content:center">'
            f'<span style="font-family:Anton,sans-serif;font-size:{size*0.5:.0f}px;line-height:1;letter-spacing:{size*0.01:.1f}px;color:#fff">C<span style="color:{RED}">U</span></span></div>')

def banner_html():
    # 2560 x 1440; safe area 1546 x 423 centred (x 507-2053, y 508-931)
    return (f'<div style="width:2560px;height:1440px;position:relative;overflow:hidden;background:{PAPER}">'
            f'<div style="position:absolute;left:0;right:0;top:625px;height:190px;background:{RED}"></div>'
            f'<div style="position:absolute;left:530px;top:592px;padding:18px 24px;background:{PAPER}">{logo(1.2)}</div>'
            f'<p style="position:absolute;left:1040px;top:686px;margin:0;font-family:Anton,sans-serif;font-size:66px;line-height:1;color:#fff;letter-spacing:3px">HOW MONEY REALLY WORKS</p>'
            f'<div style="position:absolute;left:1750px;top:560px">{face(7, 295)}</div></div>')

def thumb_html(lead, key, n):
    lead, key = html.escape(lead.upper()), html.escape(key.upper())
    return (f'<div id="t" style="width:1280px;height:720px;position:relative;overflow:hidden;background:#fff">'
            f'<p id="lead" style="position:absolute;left:60px;top:58px;width:800px;margin:0;font-family:Anton,sans-serif;font-size:96px;line-height:1;color:{INK}">{lead}</p>'
            f'<p id="key" style="position:absolute;left:60px;top:190px;width:820px;margin:0;font-family:Anton,sans-serif;font-size:190px;line-height:1.12;color:{INK}">'
            f'<span style="background:{YEL};padding:0 24px;-webkit-box-decoration-break:clone;box-decoration-break:clone">{key}</span></p>'
            f'<div style="position:absolute;right:10px;bottom:-24px">{face(n, 560)}</div>'
            f'<div style="position:absolute;left:60px;bottom:44px">{logo(0.42)}</div></div>'
            '<script>(function(){function fit(id,maxH){var e=document.getElementById(id),f=parseFloat(e.style.fontSize);'
            'while((e.scrollWidth>e.clientWidth+2||e.offsetHeight>maxH)&&f>30){f-=4;e.style.fontSize=f+"px";}}'
            'fit("lead",110);var l=document.getElementById("lead");document.getElementById("key").style.top=(l.offsetTop+l.offsetHeight+28)+"px";'
            'fit("key",720-(l.offsetTop+l.offsetHeight+28)-150);var k=document.getElementById("key");'
            'var top=Math.max(40,(600-(l.offsetHeight+28+k.offsetHeight))/2);l.style.top=top+"px";k.style.top=(top+l.offsetHeight+28)+"px";})();</script>')

async def render(items):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for body, w, h, out, transparent in items:
            pg = await b.new_page(viewport={'width': w, 'height': h or 900})
            await pg.set_content(f'<!doctype html><html><head>{FONT}{BASE}</head><body>{body}</body></html>')
            await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(600)
            if h == 0:
                await pg.locator('#cap').screenshot(path=str(out), omit_background=True)
            else:
                await pg.screenshot(path=str(out), omit_background=transparent, clip={'x': 0, 'y': 0, 'width': w, 'height': h})
            await pg.close()
        await b.close()

def kit(outdir):
    d = pathlib.Path(outdir); d.mkdir(parents=True, exist_ok=True)
    items = [
        (icon_html(800), 800, 800, d / 'icon-800.png', False),
        (icon_html(150, square=False), 150, 150, d / 'watermark-150.png', True),
        (banner_html(), 2560, 1440, d / 'banner-2560x1440.png', False),
        (f'<div id="cap" style="display:inline-block">{logo(2.0)}</div>', 1600, 0, d / 'logo-transparent.png', True),
        (f'<div style="width:1200px;height:600px;background:#fff;display:flex;align-items:center;justify-content:center">{logo(2.2)}</div>', 1200, 600, d / 'logo-on-white.png', False),
        (f'<div style="width:1200px;height:600px;background:{INK};display:flex;align-items:center;justify-content:center">{logo(2.2)}</div>', 1200, 600, d / 'logo-on-black.png', False),
    ]
    asyncio.run(render(items))
    return d

def thumb(lead, key, n, out):
    asyncio.run(render([(thumb_html(lead, key, int(n)), 1280, 720, pathlib.Path(out), False)]))

if __name__ == '__main__':
    if sys.argv[1] == 'kit':
        print(kit(sys.argv[2]))
    elif sys.argv[1] == 'thumb':
        thumb(*sys.argv[2:6])
