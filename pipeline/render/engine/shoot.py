"""Film a page that defines render(t) and TOTAL, at 30 fps, into an mp4 (no sound).
usage: python shoot.py PAGE.html OUT.mp4 [--part i n]      (film part i of n; run parts in parallel, then concat)
       python shoot.py PAGE.html OUT.mp4 --range A Z         (film frames A..Z-1 only: one chunk, see chunks.py)
       python shoot.py PAGE.html STILLS_DIR --stills 12.5 40 ...   (JPEG stills to check before a full render)
       python shoot.py PAGE.html OUT.mp4 --range A Z --draft MODE   (draft film, 20 Dec 2026: MODE = dsf (1280x720 straight from the browser) or scale (1080p, ffmpeg scales to 720p); env YS_DRAFT=MODE does the same)
       python shoot.py PAGE.html OUT.mp4 --probe K           (every K-th frame at 320 px wide, for the pre-render hold map:
                                                            pipeline/qa/seam_stills.py; output plays at 30/K fps)"""
import asyncio, subprocess, sys, os, pathlib
FPS = 30
DRAFT_MODES = ('dsf', 'scale')
SHOW = '(async()=>{render(__T__);await Promise.all([...document.images].map(i=>i.decode?i.decode().catch(()=>0):0))})()'      # draw the frame, then wait until every picture on it is decoded (no blank picture)
async def main(page, out, part=(0, 1), stills=None, rng=None, probe=0, draft=''):
    from playwright.async_api import async_playwright   # inside main (20 Dec 2026): the argument checks run without a browser library
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=(2 / 3 if draft == 'dsf' else 1))   # draft 'dsf': the page lays out at 1920x1080 and the screenshot is 1280x720
        await pg.goto(pathlib.Path(page).resolve().as_uri()); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(1500)
        if stills:
            pathlib.Path(out).mkdir(parents=True, exist_ok=True)
            for t in sorted(stills):       # in time order: each chapter's pictures are loaded once and released when the next chapter starts (PILOT_LESSONS 206)
                await pg.evaluate(f"typeof preloadFor==='function'&&preloadFor({t},{t})"); await pg.evaluate(SHOW.replace('__T__', str(t))); await pg.screenshot(path=f'{out}/still_{t}.jpg', type='jpeg', quality=85)
            await b.close(); return
        N = int(await pg.evaluate('TOTAL') * FPS); i, n = part; a, z = N * i // n, N * (i + 1) // n
        if rng: a, z = rng
        tmp = f'{out}.{os.getpid()}.tmp.mp4'          # unique per process: two runs never write the same temp file (16 Dec 2026, PILOT_LESSONS 70)
        k = probe or 1
        ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS / k), '-i', '-', '-c:v', 'libx264']
                              + (['-vf', 'scale=320:-2'] if probe else ['-vf', 'scale=1280:720'] if draft == 'scale' else []) + ['-preset', 'ultrafast' if draft else 'veryfast', '-crf', '26' if draft else '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for f in range(a, z, k):
            if (f - a) % 90 == 0: await pg.evaluate(f"typeof preloadFor==='function'&&preloadFor({f / FPS},{min(f + 90, z) / FPS})")      # (hook pages define no preloadFor: skipped there, 21 Dec 2026 review 7 row 1) three seconds of pictures at a time, the rest released (PILOT_LESSONS 206)
            await pg.evaluate(SHOW.replace('__T__', str(f / FPS))); ff.stdin.write(await pg.screenshot(type='jpeg', quality=60 if probe else 75 if draft else 92))
            if (f - a) % 900 == 0 and not rng: print(f'{out}: {f - a}/{z - a}', flush=True)
        ff.stdin.close(); r = ff.wait(); await b.close()
        if r == 0: os.replace(tmp, out); print('done', out, flush=True) if not rng else None
        else: sys.exit(r)
def lock():      # Q12: a film is heavy; the render, pack or chunk step that started it already holds the lock, so it passes
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import heavylock; heavylock.acquire('shoot')


args = sys.argv[1:]
DRAFT = args[args.index('--draft') + 1] if '--draft' in args else os.environ.get('YS_DRAFT', '')
if DRAFT and DRAFT not in DRAFT_MODES: sys.exit(f'shoot: --draft / YS_DRAFT is one of {DRAFT_MODES}, not {DRAFT!r}')
if '--stills' in args:
    k = args.index('--stills'); lock(); asyncio.run(main(args[0], args[1], stills=[float(x) for x in args[k + 1:]]))
elif '--probe' in args:
    k = args.index('--probe'); r = args.index('--range') if '--range' in args else None; lock(); asyncio.run(main(args[0], args[1], probe=int(args[k + 1]), rng=(int(args[r + 1]), int(args[r + 2])) if r else None))      # --probe K --range A Z: the probe of one stretch only (R18c trial, 20 Dec 2026)
elif '--range' in args:
    k = args.index('--range'); lock(); asyncio.run(main(args[0], args[1], rng=(int(args[k + 1]), int(args[k + 2])), draft=DRAFT))
elif '--part' in args:
    k = args.index('--part'); lock(); asyncio.run(main(args[0], args[1], part=(int(args[k + 1]), int(args[k + 2])), draft=DRAFT))
else:
    lock(); asyncio.run(main(args[0], args[1]))
