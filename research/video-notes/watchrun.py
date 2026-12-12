import json, subprocess, time, pathlib, concurrent.futures as cf
W='/home/claude/tools/claude-video/skills/watch/scripts/watch.py'
OUT=pathlib.Path('/home/claude/topics/watch'); OUT.mkdir(exist_ok=True)
Q=('Report with timestamps: 1) key points and claims in order, with any figures stated; 2) if this segment starts at 0:00, how the first 30 seconds hook the viewer; '
   '3) scene-by-scene visuals (charts, slides, footage, maps, animation style, on-screen text, colours); 4) pacing (how often the picture changes); 5) anything weak, unclear or missing. Concise.')
def fmt(s): return f"{s//60}:{s%60:02d}"
def chunk(i, a, b, f):
    if f.exists() and '## Answer' in f.read_text(): return 'cached'
    for k in range(5):
        r=subprocess.run(['python3',W,f'https://www.youtube.com/watch?v={i}','--engine','gemini','--start',fmt(a),'--end',fmt(b),'--question',Q],capture_output=True,text=True,timeout=560)
        f.write_text(r.stdout)
        if '## Answer' in r.stdout: return 'ok'
        time.sleep(20*(k+1))
    return 'fail'
def video(item):
    n,i,L,t,c=item; res=[]
    for a in range(0,L,300):
        b=min(L,a+300); res.append(chunk(i,a,b,OUT/f'{n}_{a//300:02d}.md'))
    return n,res
items=json.load(open('/home/claude/topics/watchlist.json'))
with cf.ThreadPoolExecutor(3) as ex:
    for n,res in ex.map(video, items): print(n,res,flush=True)
