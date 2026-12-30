#!/usr/bin/env python3
"""picks.py: choose one of the versions of each hard picture (29 Dec 2026). gpu_images.py leaves them in visuals/versions/<id>__vN.jpg; the film reads visuals/backgrounds only.

  python3 pipeline/imagery/picks.py sheet   content/<folder> [--out DIR]     contact sheets, the versions of one picture side by side with its note
  python3 pipeline/imagery/picks.py confirm content/<folder> ID=N [ID=N ...]  the art-director's choice after LOOKING: version N of ID goes to visuals/backgrounds/ID.jpg
  python3 pipeline/imagery/picks.py left    content/<folder>                  the pictures with versions and no pick yet; exit 1 while there are any

Every confirmed pick is written to visuals/picks.yaml (commit it): gpu_images.py never orders that id again. Confirming another version of the same id replaces it.
To order an id afresh: delete its line in picks.yaml, its file in backgrounds/ and its files in versions/. The sheets suggest nothing: docs/PICTURE_FIT.md says why."""
import os, pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
for _d in (pathlib.Path(__file__).resolve().parent, ROOT / 'pipeline/qa', ROOT / 'pipeline', ROOT / 'scripts'): sys.path.insert(0, str(_d))
import gpu_images as gi, imagery_plan as ip


def candidates(video):
    """-> {id: {N: path}} of the version files on this machine"""
    out = {}
    for f in sorted((pathlib.Path(video) / 'visuals/versions').glob('*.jpg')):
        i, n = gi.version_of(f.stem)
        if n: out.setdefault(i, {})[n] = f
    return out


def left(video):
    done = gi.picks(video)
    return {i: v for i, v in candidates(video).items() if i not in done}


def sheet(video, out, rows=5):
    """-> the sheet files. Versions of one picture stand side by side under its id and note"""
    from PIL import Image, ImageDraw, ImageFont
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('picks_*.jpg'): old.unlink()
    notes = (ip.load_yaml(pathlib.Path(video) / 'visuals/image_notes.yaml') or {}).get('images', {})
    todo = list(left(video).items()); font = ImageFont.load_default(size=18); W, H, head = 640, 366, 52; made = []
    for page in range(0, len(todo), rows):
        chunk = todo[page:page + rows]
        img = Image.new('RGB', (W * gi.VERSIONS, (H + head) * len(chunk)), 'white'); d = ImageDraw.Draw(img)
        for r, (i, vs) in enumerate(chunk):
            y = r * (H + head)
            d.text((8, y + 6), f'{i}: {str((notes.get(i) or {}).get("note", ""))[:200]}', fill='black', font=font)
            for n, f in vs.items():
                x = (n - 1) * W
                with Image.open(f) as im: img.paste(im.convert('RGB').resize((W - 6, H - 4)), (x, y + head))
                d.text((x + 8, y + 28), f'v{n}', fill='black', font=font)
        made.append(out / f'picks_{page // rows:02d}.jpg'); img.save(made[-1], quality=88)
    return made


def confirm(video, chosen):
    """chosen: {id: N}. All are checked before any file moves; a killed run is finished by the same command"""
    import yaml
    video = pathlib.Path(video).resolve(); have = candidates(video)
    bad = [f'{i}={n}' for i, n in chosen.items() if n not in have.get(i, {})]
    if bad: raise SystemExit(f'REFUSED: no such version on this machine: {", ".join(bad)} (python3 pipeline/imagery/picks.py left content/{video.name}). Nothing was changed.')
    done = gi.picks(video)
    for i, n in chosen.items():
        src = have[i][n]
        for s, d in ((src, video / f'visuals/backgrounds/{i}.jpg'), (video / f'visuals/versions/depth/{src.stem}.png', video / f'visuals/depth/{i}.png')):
            if not s.exists():
                d.unlink(missing_ok=True); continue      # never the depth map of another version
            d.parent.mkdir(parents=True, exist_ok=True); tmp = d.with_name(f'.{d.name}.tmp'); shutil.copyfile(s, tmp); os.replace(tmp, d)
        done[i] = dict(version=n, sha256=ip_sha(src))
    f = video / 'visuals/picks.yaml'; tmp = f.with_name(f'.{f.name}.tmp')
    tmp.write_text('# confirmed picks of the hard pictures (pipeline/imagery/picks.py)\n' + yaml.safe_dump(dict(picks=done), sort_keys=True)); os.replace(tmp, f)


def ip_sha(path):
    import hashlib
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def main(a):
    if len(a) < 2 or a[0] not in ('sheet', 'confirm', 'left'): sys.exit(__doc__)
    video = pathlib.Path(a[1]).resolve()
    if a[0] == 'sheet':
        out = a[a.index('--out') + 1] if '--out' in a else ROOT / 'WORK' / f'picks_{video.name}'
        made = sheet(video, out)
        for f in made: print(f)
        print(f'{len(left(video))} pictures to pick on {len(made)} sheet(s); look, then: python3 pipeline/imagery/picks.py confirm content/{video.name} ID=N ...')
        return 0
    if a[0] == 'confirm':
        chosen = {}
        for x in a[2:]:
            i, sep, n = x.partition('=')
            if not sep or not n.isdigit() or i in chosen: sys.exit(f'REFUSED: {x!r} is not ID=N, or ID is named twice. Nothing was changed.')
            chosen[i] = int(n)
        if not chosen: sys.exit(__doc__)
        confirm(video, chosen); print(f'{len(chosen)} placed; {len(left(video))} still to pick'); return 0
    rest = left(video)
    for i, v in rest.items(): print(f'  {i}: versions {", ".join(map(str, sorted(v)))}')
    print(f'{len(rest)} pictures still to pick'); return 1 if rest else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
