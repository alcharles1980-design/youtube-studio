"""Film a page that defines render(t) and TOTAL, at 30 fps, into an mp4 (no sound).
usage: python shoot.py PAGE.html OUT.mp4 [--part i n]      (film part i of n; run parts in parallel, then concat)
       python shoot.py PAGE.html OUT.mp4 --range A Z         (film frames A..Z-1 only: one chunk, see chunks.py)
       python shoot.py PAGE.html STILLS_DIR --stills 12.5 40 ...   (JPEG stills to check before a full render)
       python shoot.py PAGE.html OUT.mp4 --range A Z --draft MODE   (draft film, 20 Dec 2026: MODE = dsf (1280x720 straight from the browser) or scale (1080p, ffmpeg scales to 720p); env YS_DRAFT=MODE does the same)
       python shoot.py PAGE.html OUT.mp4 --probe K           (every K-th frame at 320 px wide, for the pre-render hold map:
                                                            pipeline/qa/seam_stills.py; output plays at 30/K fps)"""
import asyncio, subprocess, sys, os, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import pagefonts      # every declared font loaded before the first frame; the cloud bundle carries it
FPS = 30
X264_THREADS = 2      # PINNED (21 Dec 2026, with X264_PARTITIONS): the same frames came out differently on the 2-vCPU machine and in the cloud job (worst-frame SSIM 0.980-0.985). Two causes, both machine-dependent: ffmpeg's automatic thread count (3 here, 34 in the cloud; x264's output depends on it) and this sandbox's ffmpeg launcher changing the veryfast partitions. Both are now named in the command, so the encode is identical everywhere (cloud parity: every frame bit-identical). 2 is as fast as 3-4 on the 2-vCPU machine (the screenshots are the bottleneck). lookahead-threads is pinned too (x264 would derive it).
BROWSER_PIN = ['--disable-lcd-text']      # with it the same page gave the same pixels on Intel and on AMD (22 Dec 2026: 9 cross-fade frames of SpaceX chunk 12 differed without it; 13 other raster and font flag sets did not help)
X264_CRF = '19'      # with mbtree=0 (below): x264's mb-tree lookahead gives different results on Intel and on AMD (22 Dec 2026: the same 181 frames differed from frame 137 on; without it the files were byte-identical). 19 not 20 so that quality is not below what mb-tree at 20 gave (PSNR 40.83 vs 40.64 dB, SSIM .960 vs .956; files 23% larger).
X264_PARTITIONS = 'p8x8,b8x8,i8x8,i4x4'      # x264's own veryfast set, NAMED so that no ffmpeg launcher may swap it: this sandbox's /usr/local/bin/ffmpeg encodes veryfast with i8x8,i4x4 only unless partitions are named, which made local chunks differ from the cloud's (21 Dec 2026)
X264_PIN = ['-partitions', X264_PARTITIONS, '-threads', str(X264_THREADS), '-x264-params', f'threads={X264_THREADS}:lookahead-threads=1:stitchable=1:mbtree=0', '-movflags', '-faststart']      # stitchable=1 and -faststart are named too: this sandbox's ffmpeg launcher adds stitchable=1 (and +faststart) unless told, which made local chunk FILES differ from the cloud's in their headers and layout, though their frames were equal (21 Dec 2026, review 5 row 2). Not applied to ultrafast drafts: they keep their speed (review 5 row 5).
DRAFT_MODES = ('dsf', 'scale')
SHOW = '(async()=>{render(__T__);await Promise.all([...document.images].map(i=>i.decode?i.decode().catch(()=>0):0))})()'      # draw the frame, then wait until every picture on it is decoded (no blank picture)
async def main(page, out, part=(0, 1), stills=None, rng=None, probe=0, draft=''):
    from playwright.async_api import async_playwright   # inside main (20 Dec 2026): the argument checks run without a browser library
    async with async_playwright() as p:
        b = await p.chromium.launch(args=BROWSER_PIN); pg = await b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=(2 / 3 if draft == 'dsf' else 1))   # draft 'dsf': the page lays out at 1920x1080 and the screenshot is 1280x720
        await pg.goto(pathlib.Path(page).resolve().as_uri()); await pagefonts.load_async(pg, page); await pg.wait_for_timeout(1500)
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
                              + (['-vf', 'scale=320:-2'] if probe else ['-vf', 'scale=1280:720'] if draft == 'scale' else []) + ['-preset', 'ultrafast' if draft else 'veryfast', '-crf', '26' if draft else X264_CRF, '-pix_fmt', 'yuv420p'] + ([] if draft else X264_PIN) + [tmp], stdin=subprocess.PIPE)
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
