import asyncio, subprocess, sys, os
from playwright.async_api import async_playwright
FPS=30
async def main(i,n):
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1920,'height':1080})
        await pg.goto('file:///home/claude/pilot2/page.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(1500)
        N=int(await pg.evaluate('TOTAL')*FPS); a=N*i//n; z=N*(i+1)//n
        tmp=f'part{i}.tmp.mp4'
        ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
        for f in range(a,z):
            await pg.evaluate(f'render({f/FPS})'); ff.stdin.write(await pg.screenshot(type='jpeg',quality=92))
            if (f-a)%900==0: print(i,f-a,z-a,flush=True)
        ff.stdin.close(); r=ff.wait(); await b.close()
        if r==0: os.rename(tmp,f'part{i}.mp4'); print('done',i,flush=True)
asyncio.run(main(int(sys.argv[1]),int(sys.argv[2])))
