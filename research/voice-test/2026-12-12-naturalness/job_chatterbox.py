import json, os, subprocess, sys
subprocess.run([sys.executable,'-m','pip','install','-q','chatterbox-tts','huggingface_hub'],check=True)
from huggingface_hub import hf_hub_download, upload_file
R='Greattests/cu-tts-test'
for f in ['sample.json','fenrir_ref.wav']: hf_hub_download(R,f,repo_type='dataset',local_dir='.')
import torch, torchaudio
from chatterbox.tts import ChatterboxTTS
m=ChatterboxTTS.from_pretrained(device='cuda')
lines=json.load(open('sample.json'))
for name,ref,ex,cfg in [('cb_default',None,0.5,0.5),('cb_fenrir',"fenrir_ref.wav",0.45,0.4),('cb_fenrir_lively',"fenrir_ref.wav",0.7,0.35)]:
    wavs=[]
    for t in lines:
        w=m.generate(t,audio_prompt_path=ref,exaggeration=ex,cfg_weight=cfg) if ref else m.generate(t,exaggeration=ex,cfg_weight=cfg)
        wavs+= [w, torch.zeros(1,int(m.sr*0.45))]
    torchaudio.save(f'{name}.wav',torch.cat(wavs,dim=1),m.sr)
    upload_file(path_or_fileobj=f'{name}.wav',path_in_repo=f'out/{name}.wav',repo_id=R,repo_type='dataset')
print('DONE')
