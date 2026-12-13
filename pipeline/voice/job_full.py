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
m.prepare_conditionals('fenrir_ref.wav', exaggeration=0.45)
for i,r in enumerate(rows):
    torch.manual_seed(1000+i)
    w=m.generate(r['say'], exaggeration=0.45, cfg_weight=0.4)
    torchaudio.save(f'wav/{i:03d}.wav', w, m.sr); print(i, flush=True)
with tarfile.open('wav.tar','w') as t: t.add('wav')
upload_file(path_or_fileobj='wav.tar',path_in_repo=f'{PFX}/wav.tar',repo_id=R,repo_type='dataset'); print('DONE')
