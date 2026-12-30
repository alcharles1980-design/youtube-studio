"""push_voice.py: upload the finished narration to Hugging Face and record it in media.json (the cloud listen and pictures jobs, and any other
machine, fetch the sound from there: pipeline/imagery/media_sync.py narration). Run after voice/hook_mix.wav and voice/body.wav are final.
A SECOND cut must not overwrite the first: give a version, `push_voice.py v2` -> voice/v2/final/ (media_sync reads the highest)."""
import hashlib, json, pathlib, sys
from huggingface_hub import CommitOperationAdd, HfApi

video = pathlib.Path(__file__).resolve().parents[2]
f = video / 'media.json'; m = json.loads(f.read_text())
ver = sys.argv[1] if len(sys.argv) > 1 else ''
keys = {}
for n in ('hook_mix.wav', 'body.wav') + (('hook_sentences.json', 'body_sentences.json', 'sentences.json', 'hook_durs.json') if ver else ()):
    key = f'voice/{ver}/final/{n}' if ver else f'voice/{n}'
    if key in m['files']: sys.exit(f'push_voice: media.json already records {key}: give a new version (v2, v3 ...)')
    keys[key] = video / 'voice' / n
ops = [CommitOperationAdd(path_in_repo=m['folder'] + k, path_or_fileobj=str(p)) for k, p in keys.items()]
HfApi().create_commit(m['repo_id'], ops, commit_message=f'{video.name}: narration {ver or "v1"}', repo_type='dataset')
for k, p in keys.items():
    m['files'][k] = dict(what='narration', sha256=hashlib.sha256(p.read_bytes()).hexdigest(), size=p.stat().st_size)
f.write_text(json.dumps(m, indent=2, ensure_ascii=False) + '\n')
print('\n'.join(keys))
