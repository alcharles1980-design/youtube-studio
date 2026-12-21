"""A full render Albert sent back for rework (media.json "superseded") is not stage evidence; an unmarked one still is (19 Dec 2026)."""
import json, sys, tempfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
import engine

def _video(entry):
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'media.json').write_text(json.dumps({'files': {'previews/full-v1-1080p.mp4': entry}})); return d

def test_unmarked_full_render_is_evidence():
    assert [s for s, _ in engine.stage_evidence(_video({'what': 'v1'}))] == [9]

def test_superseded_full_render_is_not_evidence():
    assert engine.stage_evidence(_video({'what': 'v1', 'superseded': '19 Dec 2026: rework asked'})) == []

if __name__ == '__main__':
    test_unmarked_full_render_is_evidence(); test_superseded_full_render_is_not_evidence(); print('superseded cut test: all good')
