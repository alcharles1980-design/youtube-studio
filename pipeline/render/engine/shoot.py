"""Film a page that defines render(t) and TOTAL, at 30 fps, into an mp4 (no sound).
usage: python shoot.py PAGE.html OUT.mp4 [--part i n]      (film part i of n; run parts in parallel, then concat)
       python shoot.py PAGE.html OUT.mp4 --range A Z         (film frames A..Z-1 only: one chunk, see chunks.py)
       python shoot.py PAGE.html STILLS_DIR --stills 12.5 40 ...   (JPEG stills to check before a full render)
       python shoot.py PAGE.html OUT.mp4 --probe K           (every K-th frame at 320 px wide, for the pre-render hold map:
                                                            pipeline/qa/seam_stills.py; output plays at 30/K fps)"""
import asyncio, subprocess, sys, os, pathlib
from playwright.async_api import async_playwright
FPS = 30
async def main(page, out, part=(0, 1), stills=None, rng=None, probe=0):
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1920, 'height': 1080})
        await pg.goto(pathlib.Path(page).resolve().as_uri()); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(1500)
        if stills:
            pathlib.Path(out).mkdir(parents=True, exist_ok=True)
            for t in stills:
                await pg.evaluate(f'render({t})'); await pg.screenshot(path=f'{out}/still_{t}.jpg', type='jpeg', quality=85)
            await b.close(); return
        N = int(await pg.evaluate('TOTAL') * FPS); i, n = part; a, z = N * i // n, N * (i + 1) // n
        if rng: a, z = rng
        tmp = f'{out}.{os.getpid()}.tmp.mp4'          # unique per process: two runs never write the same temp file (16 Dec 2026, PILOT_LESSONS 70)
        k = probe or 1
        ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS / k), '-i', '-', '-c:v', 'libx264']
                              + (['-vf', 'scale=320:-2'] if probe else []) + ['-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for f in range(a, z, k):
            await pg.evaluate(f'render({f / FPS})'); ff.stdin.write(await pg.screenshot(type='jpeg', quality=60 if probe else 92))
            if (f - a) % 900 == 0 and not rng: print(f'{out}: {f - a}/{z - a}', flush=True)
        ff.stdin.close(); r = ff.wait(); await b.close()
        if r == 0: os.replace(tmp, out); print('done', out, flush=True) if not rng else None
        else: sys.exit(r)
args = sys.argv[1:]
if '--stills' in args:
    k = args.index('--stills'); asyncio.run(main(args[0], args[1], stills=[float(x) for x in args[k + 1:]]))
elif '--probe' in args:
    k = args.index('--probe'); asyncio.run(main(args[0], args[1], probe=int(args[k + 1])))
elif '--range' in args:
    k = args.index('--range'); asyncio.run(main(args[0], args[1], rng=(int(args[k + 1]), int(args[k + 2]))))
elif '--part' in args:
    k = args.index('--part'); asyncio.run(main(args[0], args[1], part=(int(args[k + 1]), int(args[k + 2]))))
else:
    asyncio.run(main(args[0], args[1]))
