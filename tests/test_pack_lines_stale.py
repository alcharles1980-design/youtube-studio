"""pictures_pack refuses a voice/lines.json that no longer matches script.md (PILOT_LESSONS 99, 19 Dec 2026)."""
import json, pathlib, sys, tempfile, shutil
R = pathlib.Path(__file__).resolve().parents[1]
for d in ('pipeline/qa', 'pipeline/voice', 'pipeline/render/engine'): sys.path.insert(0, str(R / d))
import pictures_pack as pp, prep_lines

def _video(script):
    v = pathlib.Path(tempfile.mkdtemp()); (v / 'voice').mkdir(); (v / 'script.md').write_text(script); return v

S = "## Hook\n[note] One sentence here. Two sentences here.\n"
def test_fresh():
    v = _video(S); rows = prep_lines.prep(S); assert pp.lines_stale(v, rows) == ''
def test_count():
    v = _video(S); rows = prep_lines.prep(S)[:1]; assert 'sentences in lines.json' in pp.lines_stale(v, rows)
def test_text():
    v = _video(S); rows = prep_lines.prep(S); rows[1]['text'] = 'Changed.'; assert 'differ' in pp.lines_stale(v, rows)
if __name__ == '__main__':
    test_fresh(); test_count(); test_text(); print('pack lines stale test: all good')
