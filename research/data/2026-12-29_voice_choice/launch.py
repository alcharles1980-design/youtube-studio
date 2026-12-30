import json,sys,pathlib,hashlib
ROOT=pathlib.Path('/home/claude/youtube-studio-lookups')
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'pipeline/voice'),str(ROOT/'pipeline'),str(ROOT/'pipeline/render/engine')]
import launch_job as L, paidjob, spend_guard, heavylock
V=ROOT/'content/2026-12-17-spacex-filings-story/voice'; J=json.load(open(V/'v6_joined_lines.json'))
# v6's chosen take of each passage first (its setting and seed), then two more of v6's seeds at the same setting
takes={0:(.75,.33,[1000,1100,1200]),1:(.45,.4,[1300,1000,1100]),16:(.37,.36,[2000,3000,4000])}
rows=[dict(J[k],full_row=k,takes=[dict(exag=e,cfg=c,seed=s,say=J[k]['say']) for s in seeds]) for k,(e,c,seeds) in takes.items()]
W=pathlib.Path('/tmp/vc/job'); (W/'lines.json').write_text(json.dumps(rows,indent=1))
refs={'0':ROOT/'pipeline/voice/fenrir_ref.wav',**{n:pathlib.Path(f'/home/claude/voice_choice/donor_clips/{k}.wav') for n,k in (('1','Titorium'),('2','Lake'),('3','Sp46'))}}
TIMEOUT=1300; PRICE=.40; worst=TIMEOUT/3600*PRICE; video=V.parent.name
msg,nums=spend_guard.check(worst,video,''); print(f'worst ${worst:.3f}'); print(nums); 
if msg: sys.exit(msg)
if '--go' not in sys.argv: sys.exit('dry run')
heavylock.acquire('HF voice choice samples')
H=L.hf(); api=H.HfApi()
sh={n:L.sha256(p) for n,p in refs.items()}
runs=' && '.join(f'mkdir -p /work/{n} && cd /work/{n} && hf download {L.REPO} vc29/{n}/job_full.py --repo-type dataset --local-dir . && VOICE_PREFIX=vc29/{n} REF_SHA256={sh[n]} python vc29/{n}/job_full.py' for n in refs)
cmd=['bash','-c','pip install -q huggingface_hub && '+runs]
def prepare(tag):
    for n,ref in refs.items():
        for src,dst in ((W/'lines.json','lines.json'),(ROOT/'pipeline/voice/job_full.py','job_full.py'),(ref,'fenrir_ref.wav')):
            api.upload_file(path_or_fileobj=str(src),path_in_repo=f'vc29/{n}/{dst}',repo_id=L.REPO,repo_type='dataset',commit_message=f'vc29/{n} voice choice sample input')
env={'VOICE_REPO':L.REPO,'EXAG':'0.65','CFG':'0.35'}
key=paidjob.key_of('voice',video,env,L.sha256(W/'lines.json'),json.dumps(sh))
rec=paidjob.start(api,kind='voice',video=video,key=key,items=['vc29'],flavor=L.FLAVOR,price_h=PRICE,timeout=TIMEOUT,est=0.08,
    what=f'voice choice samples {video} vc29, 3 passages x 3 takes x 4 reference clips, one job',approval='',again='--again' in sys.argv,block_done=True,
    approved_by='Claude (under the $3 run limit; caller cap $0.15)',prepare=prepare,
    create=lambda tag,labels: api.run_job(image=L.IMAGE,command=cmd,flavor=L.FLAVOR,env=env,secrets={'HF_TOKEN':H.get_token()},timeout=TIMEOUT,labels=labels))
print('job',rec['job_id'])
