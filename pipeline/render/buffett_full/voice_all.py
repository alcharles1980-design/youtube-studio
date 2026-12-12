import re,json,sys,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/youtube-studio/.claude/skills/capital-unwrapped-brand/scripts'); import voice
from say import normalize
from kokoro_onnx import Kokoro
s=open('/home/claude/youtube-studio/content/2026-12-pilot-buffett/script-draft2.md').read()
s=s.split('\n## Sources')[0]
paras=[];sec=None
for line in s.splitlines():
    if line.startswith('## '): sec=line[3:]; continue
    m=re.match(r'\[([^\]]*)\]\s*(.*)',line)
    if m and sec: paras.append({'sec':sec,'vis':m.group(1),'text':m.group(2)})
m,v=voice.models(); k=Kokoro(str(m),str(v))
out=[];t=0.0;sr=24000;rows=[];prevsec=None
for pi,p in enumerate(paras):
    if prevsec and p['sec']!=prevsec:
        gap=np.zeros(int(sr*0.7),dtype=np.float32); out.append(gap); t+=0.7
    prevsec=p['sec']
    sents=[x for x in re.split(r'(?<=[.?!:])\s+(?=[A-Z0-9"])',p['text']) if x.strip()]
    for si,x in enumerate(sents):
        a,sr=k.create(normalize(x),voice='am_fenrir',speed=0.9,lang='en-us')
        a=a.astype(np.float32); pad=np.zeros(int(sr*0.18),dtype=np.float32)
        d=(len(a)+len(pad))/sr
        rows.append({'p':pi,'s':si,'sec':p['sec'],'vis':p['vis'],'text':x,'t0':round(t,3),'dur':round(d,3)})
        out+=[a,pad]; t+=d
    pad=np.zeros(int(sr*0.12),dtype=np.float32); out.append(pad); t+=0.12
    print(pi,round(t,1),flush=True)
sf.write('vo/full.wav',np.concatenate(out),sr); json.dump(rows,open('sentences.json','w'),indent=0)
print('total',round(t,1))
