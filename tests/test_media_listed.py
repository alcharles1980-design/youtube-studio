"""media_listed: a file the video loads that is not in the manifest FAILs (21 Dec 2026, incorporation_desk.jpg). Run: python3 tests/test_media_listed.py"""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/imagery'))
import media_listed as ml, media_sync

fails = []
with tempfile.TemporaryDirectory() as t:
    v = pathlib.Path(t) / '2099-01-01-x'; vis = v / 'visuals'; (vis / 'backgrounds').mkdir(parents=True)
    (vis / 'spec.py').write_text("SPEC = [dict(bg='desk', steps=[[dict(k='bgm', img='room')], [dict(k='split', a=dict(img='left'))]])]\n")
    (vis / 'hook_page.py').write_text("x = \"bg('hkopen', p)\"\n")
    (vis / 'scenes.py').write_text("SCENE_MAP = {'start': 'incorporation_desk'}\nNEUTRAL = []\nPLAN = {}\n")      # only the drawing code loads it
    names = ('desk', 'room', 'left', 'hkopen', 'incorporation_desk')
    for n in names: (vis / f'backgrounds/{n}.jpg').write_bytes(n.encode())
    rows = [dict(path=f'visuals/backgrounds/{n}.jpg', sha256=ml.sha(vis / f'backgrounds/{n}.jpg')) for n in names if n != 'incorporation_desk']
    (vis / 'media_manifest.json').write_text(json.dumps(dict(files=rows)))
    f, i = ml.run(v)
    if not (len(f) == 1 and 'incorporation_desk' in f[0]): fails.append(f'the unlisted scene must fail alone: {f}')
    if 'incorporation_desk' not in [p.stem for _, p in media_sync.wanted(v)]: fails.append('media_sync push would not upload it')
    (vis / 'backgrounds/incorporation_desk.jpg').unlink()
    f, i = ml.run(v)
    if not (len(f) == 1 and 'not on this disk' in f[0]): fails.append(f'unlisted and absent must fail: {f}')
    (vis / 'media_manifest.json').unlink()
    if ml.run(v)[0]: fails.append('a video with no manifest is not judged')
print('\n'.join(fails) if fails else 'media_listed test: all good'); sys.exit(1 if fails else 0)
