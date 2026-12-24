#!/usr/bin/env python3
"""`engine.py brief <agent> <folder>` carries every rule of the agent's stage (pre-flight of video 3, 18 Dec 2026; Albert, 18 Dec 2026
01:21 ET: "have we run through all the learnings, mistakes that we made, that we do not make them again?").
Run: python3 tests/test_brief_rules.py. Fails on engine.py before stage_rules():
1. a video at section 3: the scriptwriter's brief has '## Rules for this stage', names `rules.py stage 3 --full`, and every id of
   channel/CURRENT_RULES.md section 3 is in it; a block over RULES_CAP says so and `brief` exits 4 (nothing is cut);
2. the brief above the rules block stays under 800 words (the block has its own cap);
3. a NOT YOUR STEP brief (voice-producer on that video) prints the voice-producer's own section (4b) and names its other sections."""
import contextlib, importlib.util, io, pathlib, re, shutil, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
spec = importlib.util.spec_from_file_location('engine', ROOT / 'scripts/engine.py'); eng = importlib.util.module_from_spec(spec); spec.loader.exec_module(eng)
fails = []
def expect(c, m):
    if not c: fails.append(m)

RULES = (ROOT / 'channel/CURRENT_RULES.md').read_text()
def ids_of(key):
    sec = next(s for s in re.split(r'(?m)^(?=## )', RULES) if s.startswith(f'## {key}. '))
    return re.findall(r'^- \*\*([^*]+)\*\*', sec, re.M)

TPL = (ROOT / 'content/_template/status.md').read_text()
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / '_template').mkdir(); shutil.copy(ROOT / 'content/_template/status.md', d / '_template/status.md'); eng.CONTENT = d
    v = d / '2026-01-09-rules'; (v / 'audits').mkdir(parents=True); (v / 'voice').mkdir(); (v / 'handoff').mkdir(); (v / 'brief.md').write_text('# Brief\n')
    out, sec = [], None
    for l in TPL.splitlines():
        h = re.match(r'## (\d+)([a-z]?)\.', l)
        if h: sec = int(h.group(1)) + (0.5 if h.group(2) else 0)
        out.append(l.replace('- [ ]', '- [x]') if sec is not None and sec <= 2 else l)
    (v / 'status.md').write_text('\n'.join(out).replace('<folder>', v.name).replace('<slug>', v.name[11:]).replace('<stage>', 'script').replace('<who / what>', 'x') + '\n')
    snap = dict(settings=dict(eng.DEFAULTS), wip=1, ready_to_upload=[], videos=[dict(eng.video_state(v), spent=0)], formula=dict(of=0, eli5=0), queue_albert=[])
    expect(snap['videos'][0]['stage'].startswith('3.'), f"fixture video should stand at section 3, is at {snap['videos'][0]['stage']}")
    def brief(*a):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): rc = eng.brief(snap, list(a))
        o = buf.getvalue(); held, over = '## HELD' in o, 'OVER THE RULES BUDGET' in o; expect(rc == (5 if held and over else 4 if over else 1 if held else 0), f'brief {a[0]}: exit {rc} (held {held}, over budget {over})')
        return buf.getvalue()
    b = brief('scriptwriter', v.name)
    expect('## Rules for this stage' in b, 'the brief has no "## Rules for this stage" block')
    if '## Rules for this stage' in b:
        top, block = b.split('## Rules for this stage', 1)
        expect('rules.py stage 3 --full' in block.splitlines()[0], 'the rules header does not name `rules.py stage 3 --full`')
        missing = [i for i in ids_of('3') if not re.search(rf'(?<![\w]){re.escape(i)}(?![\w])', block)]
        expect(not missing, f'ids of section 3 missing from the brief: {missing[:10]}')
        n = len(block.strip().splitlines())      # over the budget nothing is cut: the block says so and `brief` exits 4 (review 1 T7, 23 Dec 2026)
        over = 'OVER THE RULES BUDGET' in block
        expect(over or n <= eng.RULES_CAP, f'the rules block is {n} lines, over the cap, and does not say so')
        expect(len(top.split()) <= 800, f'the brief above the rules block is {len(top.split())} words, over 800')
    b2 = brief('voice-producer', v.name)
    expect('## NOT YOUR STEP' in b2, 'fixture: the voice-producer should get a NOT YOUR STEP brief')
    hdr = next((l for l in b2.splitlines() if l.startswith('## Rules for this stage')), '')
    expect('rules.py stage 4b --full' in hdr and 'your own section' in hdr, f'the voice-producer brief does not print its own section 4b: {hdr[:160]!r}')
    expect('rules.py stage 7' in b2 and 'rules.py stage 5' in b2, "the voice-producer brief does not name its other sections' rules (5, 7)")
    # review 2 U5: over budget is never hidden behind HELD: 0 fine, 1 held, 4 over budget, 5 both
    real_moves, real_cap, real_lines = eng.moves, eng.RULES_CAP_WORDS, eng.RULES_CAP
    for held, cap, want in ((False, 10, 4), (True, real_cap * 100, 1), (True, 10, 5)):
        eng.moves = lambda s, i, held=held: {k: dict(m, held=held, why='x') for k, m in real_moves(s, i).items()}
        eng.RULES_CAP_WORDS, eng.RULES_CAP = cap, real_lines if cap == 10 else 10 ** 6
        with contextlib.redirect_stdout(io.StringIO()): rc = eng.brief(snap, ['scriptwriter', v.name])
        expect(rc == want, f'U5: held {held}, word budget {cap}: exit {rc}, want {want}')
    eng.moves, eng.RULES_CAP_WORDS, eng.RULES_CAP = real_moves, real_cap, real_lines

if fails:
    print('FAIL brief rules:'); [print(' -', f) for f in fails]; sys.exit(1)
print('brief rules test (pre-flight, 18 Dec 2026): all good')
