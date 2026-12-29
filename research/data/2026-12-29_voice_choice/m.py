import sys,glob,json,pathlib,numpy as np,soundfile as sf
R='/home/claude/youtube-studio-lookups/pipeline'
sys.path[:0]=[R+'/qa',R+'/voice']
import sound_check as S, monotony_gate as G
from faster_whisper import WhisperModel
out={}
def f0db(p):
    y=G.read_audio(p); f0,db=G.frames(y); return f0,db
files=sorted(glob.glob('/tmp/vc/donors/voice-donations/*.wav'))
for p in files:
    a=S.load(p); f0,db=f0db(p); sp=db>np.percentile(db,95)-30; v=(f0>0)&sp
    n=480; e=10*np.log10(np.mean(a[:len(a)//n*n].reshape(-1,n)**2,1)+1e-12)
    info=sf.info(p)
    r=dict(dur=round(info.duration,2),sr=info.samplerate,
      hz=round(float(np.median(f0[v])),1) if v.any() else 0,
      var=round(float((12*np.log2(f0[v]/np.median(f0[v]))).std()),2) if v.any() else 0,
      snr=round(float(np.percentile(e,95)-np.percentile(e,3)),1), floor=round(float(np.percentile(e,3)),1),
      clip=int((np.abs(a)>.995).sum()), clar=S.clarity(a), fade=S.fade(a), peak=round(float(20*np.log10(np.abs(a).max()+1e-9)),1))
    x,_=sf.read(p,dtype='float32'); 
    spec=np.abs(np.fft.rfft(a.reshape(-1)))**2; fr=np.fft.rfftfreq(len(a),1/S.SR)
    r['warm']=round(float(10*np.log10(spec[(fr>80)&(fr<400)].sum()/spec[(fr>2000)&(fr<8000)].sum())),1)
    r['hi']=round(float(fr[np.searchsorted(np.cumsum(spec)/spec.sum(),.999)]))
    out[pathlib.Path(p).stem]=r
json.dump(out,open('/tmp/vc/measure.json','w'))
m=WhisperModel('small.en',device='cpu',compute_type='int8'); ml=WhisperModel('small',device='cpu',compute_type='int8')
for k,r in out.items():
    if not (70<r['hz']<165): continue
    p=f'/tmp/vc/donors/voice-donations/{k}.wav'
    y=G.read_audio(p) if G.SR==16000 else __import__('scipy.signal').signal.resample_poly(S.load(p),2,3); y=y.astype('float32')
    _,info=ml.transcribe(y,beam_size=1)
    r['lang']=info.language; r['lp']=round(info.language_probability,2)
    if info.language!='en': continue
    segs,_=m.transcribe(y,beam_size=3,word_timestamps=True); segs=list(segs)
    r['text']=' '.join(s.text.strip() for s in segs); ws=[w for s in segs for w in s.words]
    r['logp']=round(float(np.mean([s.avg_logprob for s in segs])),3) if segs else -9
    r['prob']=round(float(np.mean([w.probability for w in ws])),3) if ws else 0
    r['wps']=round(len(ws)/max(.1,ws[-1].end-ws[0].start),2) if ws else 0
    r['pause']=round(max([b.start-a_.end for a_,b in zip(ws,ws[1:])] or [0]),2)
    json.dump(out,open('/tmp/vc/measure.json','w'))
json.dump(out,open('/tmp/vc/measure.json','w')); print('done',len(out))
