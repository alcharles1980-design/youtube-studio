"""media_sync push records each file under its real path inside the video folder (v4pack_review 22 Dec 2026 row 1:
a file at visuals/ top level or two folders down was stored as visuals/<parent name>/<file> and fetch restored it to the wrong place)."""
import json, pathlib, sys, tempfile, types
R = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'pipeline/imagery'))
import media_sync

calls = []
hub = types.ModuleType('huggingface_hub')
class Api:
    def create_repo(self, *a, **k): pass
    def create_commit(self, repo, ops, **k): calls.extend(ops)
hub.HfApi = Api
hub.CommitOperationAdd = lambda path_in_repo, path_or_fileobj: (path_in_repo, path_or_fileobj)
sys.modules['huggingface_hub'] = hub

with tempfile.TemporaryDirectory() as d:
    video = pathlib.Path(d) / '2026-12-30-test'
    files = [video / 'visuals/logo.png', video / 'visuals/fonts/sub/f.ttf', video / 'visuals/archive/a.jpg']
    for f in files: f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(f.name.encode())
    media_sync.wanted = lambda v: [(f.parent.name, f) for f in files]
    media_sync.push(video)
    m = json.loads((video / 'visuals/media_manifest.json').read_text())
    paths = sorted(r['path'] for r in m['files'])
    assert paths == ['visuals/archive/a.jpg', 'visuals/fonts/sub/f.ttf', 'visuals/logo.png'], paths
    assert sorted(p for p, _ in calls) == [f'videos/2026-12-30-test/{p}' for p in paths], calls
    for f in files: assert (video / next(r['path'] for r in m['files'] if r['path'].endswith(f.name))).resolve() == f.resolve()
print('media_sync paths: all good')
