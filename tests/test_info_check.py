"""info_check.py (19 Dec 2026, PILOT_LESSONS 89, R15). Run: python3 tests/test_info_check.py
1. synthetic specs: a grey-line document page FAILs DOCPAGE; a drawn scene with a late card FAILs EMPTY; a short kin alone FAILs THIN; a chart and a card pass;
2. the real SpaceX plan FAILs at the 2:14 and 2:19 screens (paragraph 12) when it still draws the grey doc page there (skipped, with a note, once the art-director has replaced it);
3. the NVIDIA benchmark has no DOCPAGE."""
import pathlib, sys, tempfile, json, runpy
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import info_check as ic
bad = []
def ok(c, m):
    if not c: bad.append(m)

GREY = "def doc(stage):\n    im, d = screen()\n    txt(d,(1,1),'k')\n    txt(d,(1,2),'h')\n    for k in range(9): d.rectangle((1,2,3,4), fill=(222, 220, 214))\n    return im\n\ndef chartx(stage):\n    txt(d,1,'a'); txt(d,1,'b'); txt(d,1,'c'); txt(d,1,'d'); txt(d,1,'e')\n"
def cover(name): return {'k': 'card', 'kick': '', 'big': f'<img src="bg/{name}.jpg">', 'x': 828, 'y': 456}
def run(spec_entries, sents):
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td); (td / 'visuals').mkdir(); (td / 'voice').mkdir()
        (td / 'visuals/charts.py').write_text(GREY)
        rows = [{'p': 0, 's': i, 't0': t, 'dur': d} for i, (t, d) in enumerate(sents)]
        (td / 'voice/sentences.json').write_text(json.dumps(rows))
        res, _ = ic.analyse(td, {'HOOK_PARAGRAPHS': 0, 'SPEC': spec_entries})
        return {r[1] for r in res if r[0] == 'FAIL'}
S = [(0, 5)]
ok('DOCPAGE' in run([dict(bg='paper', steps=[[cover('cv_doc_2')]])], S), 'grey doc page must FAIL DOCPAGE')
ok('DOCPAGE' in run([dict(bg='ch_doc_0', steps=[[]])], S), 'grey doc page as the background must FAIL DOCPAGE')
ok('EMPTY' in run([dict(bg='dragon', steps=[[{'k': 'card', 'kick': 'A', 'big': 'Figure here', 'x': 100, 'y': 100, 'frac': 0.6}]])], S), 'a late card on a drawn scene must FAIL EMPTY')
ok('THIN' in run([dict(bg='dragon', steps=[[{'k': 'kin', 't': 'TWO WORDS'}]])], [(0, 6)]), 'a short kin alone for 6 s must FAIL THIN')
ok(not run([dict(bg='ch_chartx_0', steps=[[]])], S), 'a chart background must pass')
ok(not run([dict(bg='dragon', steps=[[{'k': 'card', 'kick': 'WHAT IT IS', 'big': 'Seven words on a card, with a figure', 'x': 100, 'y': 100}]])], S), 'a card at once must pass')
# real videos
sp = ROOT / 'content/2026-12-17-spacex-filings-story'
if (sp / 'visuals/spec.py').exists() and 'doc' in ic.grey_pages(sp):
    spec = runpy.run_path(str(sp / 'visuals/spec.py')); res, _ = ic.analyse(sp, spec)
    near = [r for r in res if r[0] == 'FAIL' and 130 <= r[2] <= 147]
    ok({'THIN', 'DOCPAGE'} <= {r[1] for r in near}, 'the SpaceX plan must FAIL THIN (2:14) and DOCPAGE (2:19) in paragraph 12')
    print('SpaceX near 2:14-2:19:', [(ic.mmss(r[2]), r[1]) for r in near])
else: print('note: SpaceX no longer draws the grey doc page: real-plan case skipped')
nv = ROOT / 'content/2026-12-14-nvidia-jensen-huang'
if (nv / 'visuals/spec.py').exists():
    res, _ = ic.analyse(nv, runpy.run_path(str(nv / 'visuals/spec.py')))
    ok(not [r for r in res if r[1] == 'DOCPAGE'], 'NVIDIA must have no DOCPAGE')
if bad: print('FAIL:\n' + '\n'.join(bad)); sys.exit(1)
print('test_info_check: ok')
