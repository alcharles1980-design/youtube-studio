"""PILOT_LESSONS 163 (21 Dec 2026): the probe is kept, re-filmed after a page change, and the finished render's pace is checked (pipeline/qa/pace_probe.py)."""
import pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import pace_probe

def test_keep_probe_copies_film_and_sha():
    with tempfile.TemporaryDirectory() as d:
        w, o = pathlib.Path(d, 'w'), pathlib.Path(d, 'o'); w.mkdir(); o.mkdir()
        (w / 'probe_5fps.mp4').write_bytes(b'x'); (w / 'probe_5fps.page_sha').write_text('abc\n')
        assert pace_probe.keep_probe(w, o) == o / 'probe_5fps.mp4' and (o / 'probe_5fps.page_sha').exists()

def test_stale_probe_is_refilmed(monkeypatch=None):
    calls = []
    real = subprocess.run
    def fake(cmd, **k):
        calls.append(cmd); pathlib.Path(cmd[3]).write_bytes(b'new'); return subprocess.CompletedProcess(cmd, 0, b'', b'')
    with tempfile.TemporaryDirectory() as d:
        w = pathlib.Path(d); (w / 'page.html').write_text('<p>1</p>'); (w / 'probe_5fps.mp4').write_bytes(b'old'); (w / 'probe_5fps.page_sha').write_text(pace_probe.sha(w / 'page.html') + '\n')
        subprocess.run = fake
        try:
            assert pace_probe.fresh_probe(w) is True and not calls          # same page: kept
            (w / 'page.html').write_text('<p>2</p>')
            assert pace_probe.fresh_probe(w) is False and len(calls) == 1   # page changed: filmed again
            assert (w / 'probe_5fps.page_sha').read_text().strip() == pace_probe.sha(w / 'page.html')
        finally: subprocess.run = real

def test_margin_note_and_finished_pace_fails_on_still_film():
    assert 'MARGIN' in pace_probe.margin_note('longest stretch without a change: 4.8 s (target')
    assert pace_probe.margin_note('longest stretch without a change: 3.0 s (target') == ''
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d, 's.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0xe8e4d8:s=640x360:r=10:d=12', '-pix_fmt', 'yuv420p', str(v)], check=True)
        fail, text = pace_probe.finished_pace(v, 0.0, 12.0)
        assert fail and 'longest stretch' in text

def test_render_video_runs_finished_pace():
    assert 'pace_probe.finished_pace' in (ROOT / 'pipeline/render/engine/render_tail.py').read_text() and 'render_tail.finish(' in (ROOT / 'pipeline/render/engine/render_video.py').read_text()
    assert 'fresh_probe' in (ROOT / 'pipeline/qa/pictures_pack.py').read_text() and 'keep_probe' in (ROOT / 'pipeline/qa/pictures_pack.py').read_text()

if __name__ == '__main__':
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f): f(); print('ok', n)
    print('PASS')
