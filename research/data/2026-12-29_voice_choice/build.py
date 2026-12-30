import json,sys,pathlib,subprocess,difflib,shutil
ROOT=pathlib.Path('/home/claude/youtube-studio-lookups')
sys.path[:0]=[str(ROOT/'pipeline/voice'),str(ROOT/'pipeline/qa'),str(ROOT/'.claude/skills'),str(ROOT/'pipeline')]
import numpy as np, soundfile as sf, scipy.signal as ss
import directed as D_, scrap_check as C, sound_check as S, listen_check as LC, monotony_gate as G, launch_job as L
from faster_whisper import WhisperModel
V=ROOT/'content/2026-12-17-spacex-filings-story/voice'; J=json.load(open(V/'v6_joined_lines.json')); D=D_.Direction(V,'v6')
OUT=pathlib.Path('/home/claude/voice_choice'); W=pathlib.Path('/tmp/vc/build'); W.mkdir(exist_ok=True)
rows=json.load(open('/tmp/vc/job/lines.json'))
m=WhisperModel('medium.en',device='cpu',compute_type='int8')
def y16(a,sr): 
    from math import gcd
    g=gcd(sr,16000); return ss.resample_poly(a,16000//g,sr//g).astype('float32')
def hear(a,sr):
    segs,_=m.transcribe(y16(a,sr),language='en',beam_size=5,condition_on_previous_text=False)
    return ' '.join(s.text.strip() for s in segs)
def acc(say,text):
    return difflib.SequenceMatcher(None,D_.toks(say),D_.toks(text),autojunk=False).ratio()
def diff(say,text):
    a,b=D_.toks(say),D_.toks(text)
    return [(a[i1:i2],b[j1:j2]) for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if t!='equal']
# ---- today, cut from v6's narration
N,sr=sf.read('/home/claude/v6_voice/full/narration.wav',dtype='float32')
Sn=json.load(open('/home/claude/v6_voice/full/sentences.json'))
hooklen=sf.info('/home/claude/v6_voice/full/hook.wav').duration
def span(k):
    ss_=[r for r in Sn if r['passage']==k]; off=0 if k<4 else hooklen
    return off+ss_[0]['t0'], off+ss_[-1]['t0']+ss_[-1]['dur'], ss_
pieces=[]; srows=[]; t=0.0
for k in (0,1,16):
    a0,a1,rs=span(k); seg=N[int(round(a0*sr)):int(round(a1*sr))].copy(); f=int(.008*sr)
    if k==16: seg[:f]*=np.linspace(0,1,f)
    seg[-f:]*=np.linspace(1,0,f) if k!=0 else 1
    for r in rs: srows.append(dict(passage=k,t0=round(t+r['t0']+(0 if k<4 else hooklen)-a0,3),dur=r['dur'],say=r['say']))
    pieces.append(seg); t+=len(seg)/sr
today=np.concatenate(pieces); sf.write(W/'0.wav',today,sr,subtype='PCM_16'); json.dump(srows,open(W/'0.json','w'))
target=D_.lufs(W/'0.wav'); print('target LUFS',target)
report={'target':target,'voices':{}}
NAMES={'1':'1_Titorium_donor_calm','2':'2_Lake_donor_lively','3':'3_Sp46_donor_british','0ctl':None}
takedir=pathlib.Path('/tmp/vc/takes')
for n in ('0ctl','1','2','3'):
    d=takedir/('0' if n=='0ctl' else n)/'wav'
    chosen=[]; info=[]
    for i,row in enumerate(rows):
        k=row['full_row']; say=' '.join(D.lines[j]['say'] for j in J[k]['idx']); cands=[]
        force={'1':(0,0,2),'2':(2,1,2),'3':(0,0,2),'0ctl':(0,0,0)}[n]
        for q in [force[i]]:
            p=d/f'{i:03d}_{q:02d}.wav'; a,s=sf.read(p,dtype='float32')
            text=hear(a,s); A=acc(say,text); bad=None
            try:
                first,last=C.align(a,s,say); found=C.find(a,s,first,last); b,h,tl=C.trim(a,s,first,last)
                clipped=[x for x in found if x['kind'].startswith('clipped')]
            except C.WrongWords: found=[]; b=a; h=tl=0; clipped=['wrong']
            e,_=D_.envelope(b,s); fall=LC.end_fall(G.read_audio(p),len(a)/s-tl/s)
            cands.append(dict(q=q,seed=row['takes'][q]['seed'],acc=round(A,3),diff=diff(say,text),clipped=len(clipped),clar=S.clarity(b.astype(float),s),
               cut=(round(h/s,3),round(tl/s,3)),breaths=[x for x in S.breaths(b.astype(float),s) if x[1]>-30],audio=b,sr=s,path=str(p),
               lead=float(np.argmax(e>-42)*.005),tail=float(np.argmax(e[::-1]>-42)*.005),dur=len(b)/s,text=text,fall=None if fall is None else round(float(fall),3)))
        pick=cands[0]
        assert not pick['clipped']
        chosen.append((k,pick)); info.append({x:pick[x] for x in ('q','seed','acc','diff','clar','cut','breaths','text','fall','dur')}|{'passage':k})
    if n=='0ctl':
        report['control']=info; continue
    sr_=chosen[0][1]['sr']; parts=[]; rs=[]; t=0.0
    takes=[c['audio'] for _,c in chosen]
    for x,(k,c) in enumerate(chosen):
        if x+1<len(chosen):
            nk,nc=chosen[x+1]; i,j=J[k]['idx'][-1],J[nk]['idx'][0]; want=D.pause(i,'A')
            if D.lines[i]['sec']!=D.lines[j]['sec']: want+=0.3
            g=max(0.0,want-c['tail']-nc['lead'])
        else: g=0.3
        parts+=[c['audio'],D_.room(takes,sr_,g)]
        rs.append(dict(passage=k,t0=round(t,3),dur=round(c['dur']+g,3),say=' '.join(D.lines[j]['say'] for j in J[k]['idx'])))
        t+=len(c['audio'])/sr_+len(parts[-1])/sr_
    raw=np.concatenate(parts); tmp=W/f'{n}_raw.wav'; sf.write(tmp,raw,sr_,subtype='FLOAT')
    gain=target-D_.lufs(tmp); D_.one_gain(raw,sr_,W/f'{n}.wav',gain)
    L2=D_.lufs(W/f'{n}.wav')
    if abs(L2-target)>.15: D_.one_gain(raw,sr_,W/f'{n}.wav',gain+target-L2)
    json.dump(rs,open(W/f'{n}.json','w')); report['voices'][n]=dict(takes=info,gain=round(gain,2))
# ---- encode and measure what Albert hears
names={'0':'0_today','1':'1_calm_american_man','2':'2_lively_american_man','3':'3_british_man'}
for n,name in names.items():
    mp3=OUT/f'{name}.mp3'
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(W/f'{n}.wav'),'-c:a','libmp3lame','-b:a','192k',str(mp3)],check=True)
    if n=='0': t_mp3=D_.lufs(mp3)
    else:
        base=report['voices'][n]['gain']; raw_,sr_=sf.read(W/f'{n}_raw.wav',dtype='float32'); g=D_.lufs(W/f'{n}.wav')-D_.lufs(W/f'{n}_raw.wav')
        for _ in range(4):
            d_=t_mp3-D_.lufs(mp3)
            if abs(d_)<=.15: break
            g+=d_; D_.one_gain(raw_,sr_,W/f'{n}.wav',g)
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(W/f'{n}.wav'),'-c:a','libmp3lame','-b:a','192k',str(mp3)],check=True)
        _,over=D_.one_gain(raw_,sr_,W/f'{n}.wav',g); report['voices'][n].update(gain=round(g,2),at_limiter=round(over,5))
    a=S.load(mp3); f0,db=G.frames(G.read_audio(W/f'{n}.wav')); v=(f0>0)&(db>np.percentile(db,95)-30)
    x=a[:len(a)//480*480].reshape(-1,480); e=10*np.log10((x**2).mean(1)+1e-12)
    rs=json.load(open(W/f'{n}.json')); full=' '.join(r['say'] for r in rs); text=hear(a,S.SR)
    sc=subprocess.run([sys.executable,str(ROOT/'pipeline/voice/scrap_check.py'),str(W/f'{n}.wav'),str(W/f'{n}.json'),'--out',str(ROOT/f'research/data/2026-12-29_voice_choice/scrap_{name}.md')],capture_output=True,text=True)
    r=report['voices'].setdefault(n,{})
    r.update(name=name,sec=round(len(a)/S.SR,1),lufs=D_.lufs(mp3),hz=round(float(np.median(f0[v])),1),var=round(float((12*np.log2(f0[v]/np.median(f0[v]))).std()),2),
      clar=S.clarity(a),fade=S.fade(a),floor=round(float(np.percentile(e,3)),1),snr=round(float(np.percentile(e,95)-np.percentile(e,3)),1),
      breaths=S.breaths(a),acc=round(acc(full,text),3),diff=diff(full,text),text=text,scrap=sc.stdout.strip(),sha=L.sha256(mp3))
    print(name,{k:v for k,v in r.items() if k not in ('takes','text')})
# donor / reference pitch
for n,f in (('0',ROOT/'pipeline/voice/fenrir_ref.wav'),('1',OUT/'donor_clips/Titorium.wav'),('2',OUT/'donor_clips/Lake.wav'),('3',OUT/'donor_clips/Sp46.wav')):
    y=G.read_audio(f); f0,db=G.frames(y); v=(f0>0)&(db>np.percentile(db,95)-30); a=S.load(f)
    report['voices'][n]['ref']=dict(hz=round(float(np.median(f0[v])),1),clar=S.clarity(a),fade=S.fade(a))
    print(n,report['voices'][n]['ref'])
json.dump(report,open(ROOT/'research/data/2026-12-29_voice_choice/measures.json','w'),indent=1,default=str)
for n in report['voices']:
    for t in report['voices'][n].get('takes',[]): print(n,t['passage'],t['q'],t['seed'],t['acc'],t['clar'],t['cut'],t['fall'],t['breaths'],t['diff'])
for t in report['control']: print('ctl',t['passage'],t['acc'],t['clar'],t['dur'],t['diff'])
