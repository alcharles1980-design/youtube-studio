import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
topics=sys.argv[1:]
def run(t):
    r=subprocess.run(["yt-dlp","--no-warnings","--flat-playlist","-J",f"ytsearch15:{t}"],capture_output=True,text=True,timeout=120)
    es=[e for e in json.loads(r.stdout)["entries"] if e.get("view_count")]
    es.sort(key=lambda e:e["view_count"],reverse=True)
    big=sum(1 for e in es if e["view_count"]>=500_000)
    top=es[0] if es else {}
    return t,big,top.get("view_count",0),(top.get("title") or "")[:55],(top.get("channel") or "")[:16]
with ThreadPoolExecutor(5) as ex:
    for t,big,v,ti,ch in ex.map(run,topics): print(f"{t[:34]:34} | 500K+ vids:{big:2} | top {v:>11,} {ch} | {ti}")
