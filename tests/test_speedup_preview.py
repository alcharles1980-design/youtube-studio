"""Speed-up item 1 (20 Dec 2026, PILOT_LESSONS 116): scripts/preview.py picks the busiest stretch, makes contact sheets; a FULL render of a video from 2026-12-17 needs a dated
'preview sent to Albert' line in status.md (contract_check.preview_sent / render_gate); --for-albert-review still works and is logged; a draft is not asked."""
import json, pathlib, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'scripts')); sys.path.insert(0, str(R / 'pipeline/qa')); sys.path.insert(0, str(R / 'pipeline/render/engine'))
import contract_check as cc, preview

def test_busiest_window():
    paras = [dict(t0=t) for t in (0, 50, 100, 150, 200, 250)]
    beats = [dict(t0=t) for t in (1, 2, 60, 110, 111, 112, 113, 120, 130, 140, 160, 260)]
    a, z = preview.busiest_window(beats, paras, 300, 120)
    assert (a, z) == (50.0, 170.0), (a, z)                          # 9 beats in 50-170
    assert preview.busiest_window(beats, paras, 90, 120) == (0.0, 90.0)   # a short body: all of it

def test_contact_sheets():
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); st = []
        for i in range(31):
            f = d / f'still_{i}.jpg'; Image.new('RGB', (1920, 1080), (i * 7, 50, 90)).save(f); st.append((float(i), 'body', f))
        files = preview.contact_sheets(st, d / 'out')
        assert [f.name for f in files] == ['contact_00.jpg', 'contact_01.jpg']        # 30 a sheet
        assert Image.open(files[0]).size == (preview.COLS * preview.TW, preview.ROWS * preview.TH)

def mkvideo(d, name, status):
    v = pathlib.Path(d) / name; v.mkdir(parents=True); (v / 'status.md').write_text(status); return v

def test_preview_sent_gate():
    with tempfile.TemporaryDirectory() as d:
        new = mkvideo(d, '2026-12-20-x', '## 6. Pictures\n- [ ] something\n')
        assert not cc.preview_sent(new)[0]
        (new / 'status.md').write_text('(Dated line, 20 Dec 2026 ET, showrunner: preview sent to Albert: 3 sheets)\n'); assert cc.preview_sent(new)[0]
        (new / 'status.md').write_text('preview sent to Albert (no date)\n'); assert not cc.preview_sent(new)[0]
        (new / 'status.md').write_text('20 Dec 2026: preview NOT sent to Albert yet\n'); assert not cc.preview_sent(new)[0]
        old = mkvideo(d, '2026-12-14-y', 'nothing\n'); assert cc.preview_sent(old)[0]           # before R17: not asked

def fake_run(rows):
    class P: returncode = 0; stdout = json.dumps(dict(lines=rows)); stderr = ''
    return lambda *a, **k: P()

def test_render_gate_refuses_then_escape_logged_then_draft_free(monkeypatch=None):
    import pytest
    mp = pytest.MonkeyPatch()
    try:
        mp.setattr(subprocess, 'run', fake_run([['PASS', 'ok']]))
        with tempfile.TemporaryDirectory() as d:
            v = mkvideo(d, '2026-12-20-x', 'nothing\n')
            refused, out, line = cc.render_gate(v)
            assert refused and any('PREVIEW-SENT' in l for l in out) and line == ''
            refused, out, line = cc.render_gate(v, 'Albert asked to see the full cut itself first')            # the escape still works ...
            assert not refused and 'PREVIEW-SENT' in line and 'Dated line' in line                              # ... and is logged for status.md
            refused, out, line = cc.render_gate(v, draft=True); assert not refused and line == ''             # a draft needs no preview
            (v / 'status.md').write_text('(Dated line, 20 Dec 2026 ET: preview sent to Albert)\n')
            refused, out, line = cc.render_gate(v); assert not refused and line == ''
            mp.setattr(subprocess, 'run', fake_run([['FAIL', 'LISTEN-BODY: x']]))
            assert cc.render_gate(v, 'a long enough reason here')[0]                                            # LISTEN-BODY stays an absolute refusal
    finally: mp.undo()

def test_preview_end_to_end_plan_only():
    r = subprocess.run([sys.executable, str(R / 'scripts/preview.py'), '--help'], capture_output=True, text=True)
    assert r.returncode == 0 and 'contact sheet' in r.stdout
    r = subprocess.run([sys.executable, str(R / 'scripts/preview.py'), 'content/nope'], capture_output=True, text=True, cwd=R)
    assert r.returncode == 2

if __name__ == '__main__':
    import pytest; sys.exit(pytest.main([__file__, '-q']))
