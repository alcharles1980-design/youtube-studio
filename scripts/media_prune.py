#!/usr/bin/env python3
"""Clear out media a video no longer needs on Hugging Face (process step 18c; channel/ENGINE.md section 5).

Deleting media is Albert's decision every time. This tool only PLANS unless it is given --yes after he has said yes.

usage:
  python3 scripts/media_prune.py plan  content/<folder>         what would be kept and deleted, and why (changes nothing)
  python3 scripts/media_prune.py apply content/<folder> --yes   delete exactly what `plan` lists, in one commit, and update media.json

What is kept: everything in final/ (master, upload copy, thumbnails), voice/ (the narration and the takes), and the
newest phone preview. What goes: older phone previews (previews/v<N>-...) and test renders (render/) once final/ holds
an upload copy. A file on Hugging Face that media.json does not list is reported and never deleted.
Deleted files stay in the dataset's history, so they can be restored, and so the space is not freed until the history
is squashed: that is permanent, and a separate question for Albert (it is not done by this tool). When he says yes:
`HfApi().super_squash_history(repo_id, repo_type='dataset')`, comparing every file's size and checksum before and after."""
import json, pathlib, re, sys

REPO = 'Greattests/youtube-studio-media'


def plan(folder):
    from huggingface_hub import HfApi
    v = pathlib.Path(folder).resolve(); mj = v / 'media.json'
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'pipeline/qa')); from voice_check import media_folder
    m = json.load(open(mj)); base = media_folder(mj).rstrip('/') + '/'      # stops on the template's placeholder folder
    api = HfApi()
    live = {f.path[len(base):]: f.size for f in api.list_repo_tree(m.get('repo_id', REPO), path_in_repo=base.rstrip('/'), repo_type='dataset', recursive=True) if getattr(f, 'size', None) is not None}
    listed = set(m.get('files', {}))
    # render/ goes only when BOTH the upload copy and the master exist in final/ (and the master's size matches media.json when it records one): review 05 #25
    msize = (m.get('files', {}).get('final/master-1080p.mp4') or {}); msize = msize.get('size') if isinstance(msize, dict) else None
    has_final = any(p.startswith('final/upload') for p in live) and 'final/master-1080p.mp4' in live and (msize is None or live['final/master-1080p.mp4'] == msize)
    vers = {p: int(x.group(1)) for p in live if (x := re.match(r'previews/v(\d+)[-_.]', p))}
    newest = max(vers.values(), default=None)
    keep, drop, odd = [], [], []
    for p in sorted(live):
        if p not in listed: odd.append((p, 'on Hugging Face but not in media.json: left alone'))
        elif p in vers and vers[p] < newest and has_final: drop.append((p, f'an older preview (v{vers[p]}); v{newest} is the newest'))
        elif p.startswith('render/') and has_final: drop.append((p, 'a test render; the final cut exists'))
        else: keep.append((p, 'kept'))
    missing = sorted(listed - set(live))
    return dict(video=v, mj=mj, meta=m, base=base, live=live, keep=keep, drop=drop, odd=odd, missing=missing, api=api)


def show(p):
    mb = lambda paths: sum(p['live'][x] for x, _ in paths) / 1e6
    print(f"{p['video'].name}: {len(p['live'])} files on Hugging Face, {sum(p['live'].values()) / 1e6:,.0f} MB")
    print(f"KEEP {len(p['keep'])} files, {mb(p['keep']):,.0f} MB")
    for x, _ in p['keep']: print(f"  {p['live'][x] / 1e6:8,.1f} MB  {x}")
    print(f"DELETE {len(p['drop'])} files, {mb(p['drop']):,.0f} MB" + ('' if p['drop'] else ' (nothing to clear)'))
    for x, why in p['drop']: print(f"  {p['live'][x] / 1e6:8,.1f} MB  {x}  ({why})")
    for x, why in p['odd']: print(f'NOTE  {x}: {why}')
    for x in p['missing']: print(f'NOTE  {x}: in media.json but not on Hugging Face')


def main(a):
    if len(a) < 2 or a[0] not in ('plan', 'apply'): print(__doc__); return 1
    p = plan(a[1]); show(p)
    if a[0] == 'plan' or not p['drop']: return 0
    if '--yes' not in a: print('\nNothing deleted: add --yes only after Albert has said yes to this list.'); return 1
    from huggingface_hub import CommitOperationDelete
    p['api'].create_commit(p['meta'].get('repo_id', REPO), repo_type='dataset', commit_message=f"prune {p['video'].name}: {len(p['drop'])} superseded files",
                           operations=[CommitOperationDelete(path_in_repo=p['base'] + x) for x, _ in p['drop']])
    for x, _ in p['drop']: p['meta']['files'].pop(x, None)
    p['mj'].write_text(json.dumps(p['meta'], indent=2, ensure_ascii=False) + '\n')
    print(f"\ndeleted {len(p['drop'])} files and updated media.json. They remain in the dataset's history until it is squashed.")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
