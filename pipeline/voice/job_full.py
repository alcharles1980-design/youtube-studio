import json, subprocess, sys, os, tarfile
subprocess.run([sys.executable,'-m','pip','install','-q','chatterbox-tts','huggingface_hub'],check=True)
from huggingface_hub import hf_hub_download, upload_file
R=os.environ.get('VOICE_REPO','Greattests/cu-tts-test'); PFX=os.environ.get('VOICE_PREFIX','v3')
for f in [f'{PFX}/lines.json','fenrir_ref.wav']: hf_hub_download(R,f,repo_type='dataset',local_dir='.')
import torch, torchaudio
from chatterbox.tts import ChatterboxTTS
torch.manual_seed(7)
m=ChatterboxTTS.from_pretrained(device='cuda')
rows=json.load(open(f'{PFX}/lines.json')); os.makedirs('wav',exist_ok=True)
EX=float(os.environ.get('EXAG','0.65')); CFG=float(os.environ.get('CFG','0.35'))   # R13 defaults (13 Dec 2026)
ONLY=int(os.environ.get('ONLY','0')) or len(rows)   # optional: voice only the first N lines (e.g. the hook)
rows=rows[:ONLY]
m.prepare_conditionals('fenrir_ref.wav', exaggeration=EX)
SEEDS=[int(x) for x in os.environ.get('SEEDS','').split(',') if x]   # optional: several takes per line (wav/NNN_SEED.wav)
TAR='wav.tar' if not SEEDS else 'wav_seeds.tar'   # two jobs (base + seeds) on one prefix must not overwrite each other
for i,r in enumerate(rows):
    for sd in (SEEDS or [None]):
        torch.manual_seed(1000+i if sd is None else sd+i)
        w=m.generate(r['say'], exaggeration=EX, cfg_weight=CFG)
        torchaudio.save(f'wav/{i:03d}.wav' if sd is None else f'wav/{i:03d}_{sd}.wav', w, m.sr); print(i, sd, flush=True)
with tarfile.open(TAR,'w') as t: t.add('wav')
upload_file(path_or_fileobj=TAR,path_in_repo=f'{PFX}/{TAR}',repo_id=R,repo_type='dataset'); print('DONE')
