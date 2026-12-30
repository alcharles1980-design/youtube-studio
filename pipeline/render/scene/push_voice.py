"""push_voice.py VIDEO_DIR [v2]: upload the finished narration to Hugging Face and record it in media.json (the cloud listen and pictures jobs, and any other
machine, fetch the sound from there: pipeline/imagery/media_sync.py narration). Run after voice/hook_mix.wav and voice/body.wav are final.
A SECOND cut must not overwrite the first: give a version, `push_voice.py VIDEO_DIR v2` -> voice/v2/final/ (media_sync reads the highest)."""
import hashlib, json, os, pathlib, re, sys

def main(argv):
    if len(argv) not in (1, 2) or (len(argv) == 2 and not re.fullmatch(r'v\d+', argv[1])): sys.exit('usage: python3 push_voice.py VIDEO_DIR [v2]')
    video = pathlib.Path(argv[0]).resolve(); ver = argv[1] if len(argv) > 1 else ''
    f = video / 'media.json'
    if not f.is_file(): sys.exit(f'push_voice: {f} is missing (engine.py start makes it)')
    m = json.loads(f.read_text())
    if not m.get('repo_id') or not m.get('folder') or '<' in m['folder']: sys.exit(f'push_voice: {f} needs "repo_id" and "folder": set folder to videos/{video.name}/')
    keys = {}
    for n in ('hook_mix.wav', 'body.wav') + (('hook_sentences.json', 'body_sentences.json', 'sentences.json', 'hook_durs.json') if ver else ()):
        key = f'voice/{ver}/final/{n}' if ver else f'voice/{n}'
        if key in m['files']: sys.exit(f'push_voice: media.json already records {key}: give a new version (v2, v3 ...)')
        if not (video / 'voice' / n).is_file(): sys.exit(f'push_voice: voice/{n} is missing: nothing was uploaded')
        keys[key] = video / 'voice' / n
    from huggingface_hub import CommitOperationAdd, HfApi
    ops = [CommitOperationAdd(path_in_repo=m['folder'] + k, path_or_fileobj=str(p)) for k, p in keys.items()]
    HfApi().create_commit(m['repo_id'], ops, commit_message=f'{video.name}: narration {ver or "v1"}', repo_type='dataset')
    for k, p in keys.items():
        m['files'][k] = dict(what='narration', sha256=hashlib.sha256(p.read_bytes()).hexdigest(), size=p.stat().st_size)
    tmp = f.with_name(f.name + '.tmp'); tmp.write_text(json.dumps(m, indent=2, ensure_ascii=False) + '\n'); os.replace(tmp, f)
    print('\n'.join(keys))

if __name__ == '__main__': main(sys.argv[1:])
