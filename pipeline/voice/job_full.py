import json, math, subprocess, sys, os, tarfile, time
# ROUND mode (23 Dec 2026, docs/VOICE_SPEED.md; env ROWS = the line numbers this job voices): every seed of its own lines, then the takes
# are scored HERE by pick_takes.py in a second Python with the same package versions and CPU int8 models as the workspace. This job's CPU
# still gives other word probabilities than the workspace's (docs/VOICE_SPEED.md); these scores are the reference (Albert, 23 Dec 2026).
# Takes go to cas/voice/<audio key>/, scores beside them under the scorer's key; launch_job.py --collect chooses and fetches the picks.
PICK_PY = '3.13'
PICK_PINS = ['numpy==2.5.3', 'scipy==1.18.1', 'librosa==1.0.1', 'numba==0.68.1', 'soxr==1.2.0', 'soundfile==0.14.0', 'av==19.0.2',
             'faster-whisper==1.2.1', 'ctranslate2==4.9.2', 'onnxruntime==1.29.0', 'tokenizers==0.23.3', 'huggingface_hub==2.7.0']
T0 = time.time(); TIMING = {}
def mark(name): TIMING[name] = round(time.time() - T0, 1); print(f'TIMING {name} at {TIMING[name]} s', flush=True)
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
def save_waiting(upload, what, wait=float(os.environ.get('SAVE_WAIT_S','60'))):
    """A dataset that refuses commits (429: an hourly limit) is waited out while this job's own time lasts, so finished audio is not lost and
    voiced again. The last 7 minutes are kept for the scoring; any other error goes the usual way (safe_upload, then the job fails)."""
    until = T0 + float(os.environ.get('TIMEOUT') or 1800) - 420
    while time.time() < until:
        try: upload(); return True
        except Exception as e:
            if '429' not in str(e): break
            print(f'UPLOAD {what}: the dataset refuses commits (429); trying again', flush=True); time.sleep(wait)
    return safe_upload(upload, what, tries=5, last=True)
# The voice engine is PINNED (13 Dec 2026): Resemble AI archived Chatterbox in 2026 and no longer maintains it, so nothing may
# change under us. 0.1.7 (released 26 Mar 2026) and the weights revision below are what made the pilot's approved voice.
# Change either only through a blind test and Albert's yes (QUALITY_STANDARD section 5; pipeline/voice/README.md "The pin").
def pick_env():
    """the scoring venv, built beside the synthesis (both are setup time the job pays for)"""
    sh = ("pip install -q uv && uv venv -q -p %s /work/pickenv && uv pip install -q --python /work/pickenv/bin/python %s && "
          "/work/pickenv/bin/python -c \"from faster_whisper import download_model as d; d('small.en'); d('medium.en')\"") % (PICK_PY, ' '.join(PICK_PINS))
    return subprocess.Popen(['bash', '-c', sh])
ROUND = [int(x) for x in os.environ.get('ROWS', '').split(',') if x]
SCORE_ONLY = bool(os.environ.get('SCORE_ONLY'))   # the takes are finished and on the dataset: score them, voice nothing
AKEYS = [x for x in os.environ.get('AUDIO_KEYS', '').split(',') if x]
SKEYS = [x for x in os.environ.get('SCORE_KEYS', '').split(',') if x]
TAKES = [x for x in os.environ.get('SEEDS', '').split(',') if x]
def take_file(i, s): return f'{i:03d}.wav' if s == 'base' else f'{i:03d}_{s}.wav'
PICK_ENV = pick_env() if ROUND else None
CB_VERSION=os.environ.get('CHATTERBOX_VERSION','0.1.7')
CB_REPO=os.environ.get('CHATTERBOX_WEIGHTS','ResembleAI/chatterbox')   # or our own copy of the five files, once one exists
CB_REV=os.environ.get('CHATTERBOX_REV','5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18')
if not SCORE_ONLY:
    subprocess.run([sys.executable,'-m','pip','install','-q',f'chatterbox-tts=={CB_VERSION}','huggingface_hub'],check=True)
    # The log of every job now ends this block with `pip freeze`: read the exact versions of a SUCCESSFUL job there and pin the rest of this
    # install line to them (huggingface_hub is the one not fixed by chatterbox-tts; no earlier log recorded versions, pip ran with -q).
    print(subprocess.run([sys.executable,'-m','pip','freeze'],capture_output=True,text=True).stdout,flush=True)
from huggingface_hub import hf_hub_download, upload_file
R=os.environ.get('VOICE_REPO','Greattests/cu-tts-test'); PFX=os.environ.get('VOICE_PREFIX','v3')
for f in [f'{PFX}/lines.json',f'{PFX}/fenrir_ref.wav'] + ([f'{PFX}/{x}' for x in ('pick_takes.py','spoken_forms.py','known_names.txt')] if ROUND else []): hf_hub_download(R,f,repo_type='dataset',local_dir='.')
import hashlib, shutil
LINES_SHA = hashlib.sha256(open(f'{PFX}/lines.json','rb').read()).hexdigest()
shutil.copyfile(f'{PFX}/fenrir_ref.wav','fenrir_ref.wav')   # the clip uploaded with THIS job, not the latest at the dataset root
if os.environ.get('REF_SHA256') and hashlib.sha256(open('fenrir_ref.wav','rb').read()).hexdigest()!=os.environ['REF_SHA256']: raise SystemExit('reference clip does not match the launcher\'s sha256: refusing to voice with another clip')
if not SCORE_ONLY:
    # >>> synthesis (launch_job.py keys every take by these lines: a change here voices again, a change outside does not)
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
    mark('model_loaded')
    m.prepare_conditionals('fenrir_ref.wav', exaggeration=EX)
    SEEDS=[None if x=='base' else int(x) for x in os.environ.get('SEEDS','').split(',') if x]   # optional: several takes per line (wav/NNN_SEED.wav; 'base' = wav/NNN.wav)
    TAR='wav.tar' if not SEEDS else 'wav_seeds.tar'   # two jobs (base + seeds) on one prefix must not overwrite each other
    for n,(i,r) in enumerate([(i,rows[i]) for i in ROUND] if ROUND else enumerate(rows)):
        for sd in (SEEDS or [None]):
            torch.manual_seed(1000+i if sd is None else sd+i)
            w=m.generate(r['say'], exaggeration=EX, cfg_weight=CFG)
            torchaudio.save(f'wav/{i:03d}.wav' if sd is None else f'wav/{i:03d}_{sd}.wav', w, m.sr); print(i, sd, flush=True)
        if not ROUND and (i+1)%25==0 and i+1<len(rows):   # a job that hits its timeout late still gives back what it made (review 05 #15)
            with tarfile.open('partial.tar','w') as t: t.add('wav')
            safe_upload(lambda: upload_file(path_or_fileobj='partial.tar',path_in_repo=f'{PFX}/partial_{TAR}',repo_id=R,repo_type='dataset'),'partial tar after line %d'%(i+1))
    # <<< synthesis
    mark('synthesis_done')
else:
    rows=json.load(open(f'{PFX}/lines.json')); os.makedirs('wav',exist_ok=True)
    for i,key in zip(ROUND,AKEYS):
        for s in TAKES:
            shutil.copyfile(hf_hub_download(R,f'cas/voice/{key}/take_{s}.wav',repo_type='dataset',local_dir='dl'),f'wav/{take_file(i,s)}')
    mark('takes_fetched')
if not ROUND:
    with tarfile.open(TAR,'w') as t: t.add('wav')
    safe_upload(lambda: upload_file(path_or_fileobj=TAR,path_in_repo=f'{PFX}/{TAR}',repo_id=R,repo_type='dataset'),'final tar',tries=5,last=True)
else:
    from huggingface_hub import upload_folder
    # the takes first, filed by what they voice (one commit): a scoring failure then loses no audio and no line is ever voiced twice.
    # No scores = the job ends in ERROR; nothing is scored anywhere else.
    if not SCORE_ONLY:
        for i,key in zip(ROUND,AKEYS):
            os.makedirs(f'casup/{key}',exist_ok=True)
            for s in TAKES: shutil.copyfile(f'wav/{take_file(i,s)}',f'casup/{key}/take_{s}.wav')
        save_waiting(lambda: upload_folder(folder_path='casup',path_in_repo='cas/voice',repo_id=R,repo_type='dataset'),'takes')
        mark('takes_uploaded')
    if PICK_ENV.wait(): raise SystemExit('the scoring environment could not be built (see the lines above)')
    mark('pick_env_ready')
    subprocess.run(['/work/pickenv/bin/python','-u',f'{PFX}/pick_takes.py','--score',f'{PFX}/lines.json','scores.json','.'],check=True,env=dict(os.environ,PICK_ROWS=os.environ['ROWS']))
    mark('scored')
    res={x['line']:x for x in json.load(open('scores.json'))['lines']}
    bad=[]
    for i,key,skey in zip(ROUND,AKEYS,SKEYS):
        line=res.get(i)
        if not line or any(not math.isfinite(c[x]) for c in line['takes'] for x in ('acc','clar','lastw','med','live','endr','tail')): bad.append(i); continue
        os.makedirs(f'scoreup/{key}',exist_ok=True)
        for c in line['takes']: c['sha256']=hashlib.sha256(open(f'wav/{os.path.basename(c["path"])}','rb').read()).hexdigest()      # the audio that was scored
        json.dump(dict(line,scorer=skey,run=os.environ.get('RUN_TAG',''),lines_sha=LINES_SHA,timing=TIMING,cpus=os.cpu_count()),open(f'scoreup/{key}/score_{skey}.json','w'),indent=1)
    save_waiting(lambda: upload_folder(folder_path='scoreup',path_in_repo='cas/voice',repo_id=R,repo_type='dataset'),'scores')
    if bad: raise SystemExit(f'lines {bad}: no score, or a score that is not a number')
print('DONE')
