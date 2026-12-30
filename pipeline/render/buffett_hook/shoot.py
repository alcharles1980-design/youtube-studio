import asyncio, subprocess, sys
FPS=30
async def main(stills=None):
    from playwright.async_api import async_playwright      # here, not at the top: a locked-out run refuses without needing a browser
    import pagefonts      # from ../engine, on the path below
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file:///home/claude/render30/hook.html'); await pagefonts.load_async(pg, 'hook.html'); await pg.wait_for_timeout(1500)
        total=await pg.evaluate('TOTAL')
        if stills:
            for t in stills:
                await pg.evaluate(f'render({t})'); await pg.screenshot(path=f'/home/claude/render30/still_{t}.jpg',type='jpeg',quality=80)
            await b.close(); return
        n=int(total*FPS)
        ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','video.tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(n):
            await pg.evaluate(f'render({f/FPS})')
            ff.stdin.write(await pg.screenshot(type='jpeg',quality=92))
        ff.stdin.close(); ff.wait(); await b.close(); print('frames',n)
sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/engine'); import heavylock; heavylock.acquire('buffett hook shoot')      # Q12
if len(sys.argv)>1: asyncio.run(main([float(x) for x in sys.argv[1:]]))
else: asyncio.run(main())
