import json,soundfile as sf,torch,numpy as np
from scipy.signal import resample_poly
from speechbrain.inference.interfaces import foreign_class
from speechbrain.inference.classifiers import EncoderClassifier
c=EncoderClassifier.from_hparams(source="Jzuluaga/accent-id-commonaccent_ecapa",savedir="/tmp/vc/ecapa")
d=json.load(open('/tmp/vc/measure.json'))
C=[k for k,r in d.items() if r.get('lang')=='en' and 75<r['hz']<150 and r['dur']>=8 and r['snr']>=42 and r['clip']==0 and r['fade']<=80 and r['clar']>=8 and r.get('prob',0)>=.8]
for k in C:
    a,sr=sf.read(f'/tmp/vc/donors/voice-donations/{k}.wav',dtype='float32')
    if a.ndim>1:a=a.mean(1)
    y=resample_poly(a,16000,sr).astype('float32')
    p,score,idx,lab=c.classify_batch(torch.from_numpy(y)[None])
    pr=p[0].exp() if float(p.max())<=0 else p[0]
    top=torch.topk(pr,3)
    names=c.hparams.label_encoder.ind2lab
    d[k]['accent']=[(names[int(i)],round(float(v),2)) for v,i in zip(top.values,top.indices)]
    print(k,d[k]['hz'],d[k]['accent'])
json.dump(d,open('/tmp/vc/measure.json','w'))
