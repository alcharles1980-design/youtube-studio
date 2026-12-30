import json, subprocess, sys, os, tarfile, time
def safe_upload(upload, what, tries=3, wait=10, log=lambda m: print(m, flush=True), last=False):
    """Call upload() up to `tries` times. A partial upload that still fails is logged and the job goes on (a paid job must not die on one transient
    Hugging Face error: review C 14); the FINAL upload (last=True) raises after its retries, because the job's work is lost if it is not saved."""
    for k in range(1, tries + 1):
        try: upload(); return True
        except Exception as e:
            log(f'UPLOAD {what}: attempt {k} of {tries} failed ({type(e).__name__}: {str(e)[:120]})')
            if k < tries: time.sleep(wait * k)
    if last: raise OSError(f'UPLOAD {what}: failed {tries} times; the results are only on this job and will be lost')
    msg = f'UPLOAD {what}: gave up after {tries} tries; the job went on (the next upload carries these lines too)'
    log(msg)
    return False
# The voice engine is PINNED (13 Dec 2026): Resemble AI archived Chatterbox in 2026 and no longer maintains it, so nothing may
# change under us. 0.1.7 (released 26 Mar 2026) and the weights revision below are what made the pilot's approved voice.
# Change either only through a blind test and Albert's yes (QUALITY_STANDARD section 5; pipeline/voice/README.md "The pin").
def engine_source(env):
    """-> (version, weights repo, weights revision, pip commands). CHATTERBOX_FROM_COPY=1 (launch_job.py --from-copy; off by default; 30 Dec 2026):
    the engine, the maker's watermark package (resemble-perth) and the weights come from our private copy, not from PyPI or the maker's model repo.
    Every other package still comes from PyPI."""
    version=env.get('CHATTERBOX_VERSION','0.1.7')
    copy,rev='Greattests/voice-engine-chatterbox-copy','1625f89ea19608d2234b02c1c5a32efb063077f1'
    if env.get('CHATTERBOX_FROM_COPY')!='1':
        return (version,env.get('CHATTERBOX_WEIGHTS','ResembleAI/chatterbox'),env.get('CHATTERBOX_REV','5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18'),
                [[sys.executable,'-m','pip','install','-q',f'chatterbox-tts=={version}','huggingface_hub']])
    wheels=[f'package/chatterbox_tts-{version}-py3-none-any.whl','package/resemble_perth-1.0.1-py3-none-any.whl']
    return (version,copy,rev,[['hf','download',copy,*wheels,'--revision',rev,'--local-dir','copy_engine'],   # a subprocess: pip may replace huggingface_hub
                              [sys.executable,'-m','pip','install','-q',*['copy_engine/'+w for w in wheels],'huggingface_hub']])
CB_VERSION,CB_REPO,CB_REV,CB_INSTALL=engine_source(os.environ)
for c in CB_INSTALL: subprocess.run(c,check=True)
# The log of every job now ends this block with `pip freeze`: read the exact versions of a SUCCESSFUL job there and pin the rest of this
# install line to them (huggingface_hub is the one not fixed by chatterbox-tts; no earlier log recorded versions, pip ran with -q).
print(subprocess.run([sys.executable,'-m','pip','freeze'],capture_output=True,text=True).stdout,flush=True)
from huggingface_hub import hf_hub_download, upload_file
R=os.environ.get('VOICE_REPO','Greattests/cu-tts-test'); PFX=os.environ.get('VOICE_PREFIX','v3')
for f in [f'{PFX}/lines.json',f'{PFX}/fenrir_ref.wav']: hf_hub_download(R,f,repo_type='dataset',local_dir='.')
import hashlib, shutil
shutil.copyfile(f'{PFX}/fenrir_ref.wav','fenrir_ref.wav')   # the clip uploaded with THIS job, not the latest at the dataset root
if os.environ.get('REF_SHA256') and hashlib.sha256(open('fenrir_ref.wav','rb').read()).hexdigest()!=os.environ['REF_SHA256']: raise SystemExit('reference clip does not match the launcher\'s sha256: refusing to voice with another clip')
import torch, torchaudio
from chatterbox.tts import ChatterboxTTS
torch.manual_seed(7)
from pathlib import Path
# The same five files and the same loader as ChatterboxTTS.from_pretrained in 0.1.7, at a fixed revision.
for f in ['ve.safetensors','t3_cfg.safetensors','s3gen.safetensors','tokenizer.json','conds.pt']: lp=hf_hub_download(CB_REPO,f,revision=CB_REV)
m=ChatterboxTTS.from_local(Path(lp).parent,'cuda'); print('engine',CB_VERSION,CB_REPO,CB_REV[:12],flush=True)
rows=json.load(open(f'{PFX}/lines.json')); os.makedirs('wav',exist_ok=True)
EX=float(os.environ.get('EXAG','0.65')); CFG=float(os.environ.get('CFG','0.35'))   # R13 defaults (13 Dec 2026)
ONLY=int(os.environ.get('ONLY','0')) or len(rows)   # optional: voice only the first N lines (e.g. the hook)
rows=rows[:ONLY]
m.prepare_conditionals('fenrir_ref.wav', exaggeration=EX)
SEEDS=[int(x) for x in os.environ.get('SEEDS','').split(',') if x]   # optional: several takes per line (wav/NNN_SEED.wav)
TAR='wav.tar' if not SEEDS else 'wav_seeds.tar'   # two jobs (base + seeds) on one prefix must not overwrite each other
def save_partial(what):
    with tarfile.open('partial.tar','w') as t: t.add('wav')
    safe_upload(lambda: upload_file(path_or_fileobj='partial.tar',path_in_repo=f'{PFX}/partial_{TAR}',repo_id=R,repo_type='dataset'),'partial tar after '+what)
for i,r in enumerate(rows):
    if r.get('takes'):   # a directed row (v5, 27 Dec 2026): each take carries its own setting and punctuation -> wav/NNN_TT.wav
        for t,k in enumerate(r['takes']):
            torch.manual_seed(int(k.get('seed',1000+i+100*t)))   # a retake brings its own seeds
            w=m.generate(k.get('say',r['say']), exaggeration=float(k['exag']), cfg_weight=float(k['cfg']))
            torchaudio.save(f'wav/{i:03d}_{t:02d}.wav', w, m.sr); print(i, t, flush=True)
            if t%8==7: save_partial('row %d take %d'%(i,t))
        continue
    for sd in (SEEDS or [None]):
        torch.manual_seed(1000+i if sd is None else sd+i)
        w=m.generate(r['say'], exaggeration=EX, cfg_weight=CFG)
        torchaudio.save(f'wav/{i:03d}.wav' if sd is None else f'wav/{i:03d}_{sd}.wav', w, m.sr); print(i, sd, flush=True)
    if (i+1)%25==0 and i+1<len(rows):   # a job that hits its timeout late still gives back what it made (review 05 #15)
        with tarfile.open('partial.tar','w') as t: t.add('wav')
        safe_upload(lambda: upload_file(path_or_fileobj='partial.tar',path_in_repo=f'{PFX}/partial_{TAR}',repo_id=R,repo_type='dataset'),'partial tar after line %d'%(i+1))
with tarfile.open(TAR,'w') as t: t.add('wav')
safe_upload(lambda: upload_file(path_or_fileobj=TAR,path_in_repo=f'{PFX}/{TAR}',repo_id=R,repo_type='dataset'),'final tar',tries=5,last=True); print('DONE')
if any(r.get('takes') for r in rows):   # word times of every take, on the GPU, AFTER the takes are safe (a failure here loses nothing)
    try:
        import glob, librosa
        from transformers import pipeline
        asr=pipeline('automatic-speech-recognition',model='openai/whisper-small.en',device=0)
        W={}
        for f in sorted(glob.glob('wav/*.wav')):
            y,_=librosa.load(f,sr=16000)
            o=asr({'raw':y,'sampling_rate':16000},return_timestamps='word',**({'chunk_length_s':30} if len(y)>30*16000 else {}))
            W[os.path.basename(f)[:-4]]=[[c['text'],c['timestamp'][0],c['timestamp'][1] or len(y)/16000,None] for c in o['chunks']]
        json.dump(W,open('words.json','w'))
        safe_upload(lambda: upload_file(path_or_fileobj='words.json',path_in_repo=f'{PFX}/words.json',repo_id=R,repo_type='dataset'),'word times'); print('WORDS',len(W))
    except Exception as e: print('WORDS not written:',type(e).__name__,str(e)[:300])
