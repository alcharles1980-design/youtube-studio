#!/usr/bin/env python3
"""Gates that were skipped or run late on video 2 (audit of 17 Dec 2026, Albert 03:47 ET). Each block fails on the code before this change.
Run: python3 tests/test_gate_order.py
1. engine: section 4b is three agents' work (hook lines / voice -> voice-producer, hook_page.py -> art-director, render and review -> render-engineer).
2. engine: STOP "status behind the work": files of a later stage (body.wav, a body listen report, a full render in media.json) while the first open box is earlier.
3. engine: `brief` carries the agent's lessons and shows a handoff note only when it is addressed to that agent.
4. approve.py: `record --ask <id>` answers the ask; `record` refuses to jump over an earlier open agent box unless --overtakes (then notes them, never ticks);
   `engine.py check` WARNs when an ask is open but its box is ticked.
5. render gate (contract_check.render_gate, run by render_video.py before filming): LISTEN-BODY FAIL refuses always; ROUNDS-* / PICTURES-REVIEW FAIL
   refuses unless --for-albert-review "<reason>"; `render_video.py --help` does not crash.
6. close listen: clip padding (+-1.0 s, inside the passage), spelling variants (Kuda for CUDA) but not "cootie", answers file clears a FORM? line.
launch_job.py's contract refusal is in tests/test_pipeline_launch.py; plan_holds' 4.5 s in tests/test_pipeline_plan_holds.py; deliver.py in tests/test_deliver.py."""
import contextlib, importlib.util, io, json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'pipeline/voice'))
spec = importlib.util.spec_from_file_location('engine', ROOT / 'scripts/engine.py'); eng = importlib.util.module_from_spec(spec); spec.loader.exec_module(eng)
import contract_check, listen_check, spoken_forms
fails = []
def expect(c, m):
    if not c: fails.append(m)

# ---- 1. the agents of section 4b
T4B = 'Opening (hook only; gate 9, Phase 2b of channel/PRODUCTION_PROCESS.md)'
for text, who in (('Hook lines prepared (`prep_lines.py`, `say.py --check`)', 'voice-producer'), ('Hook voiced: passages joined (V13), `hook_gaps.json`, `hook_mix.wav`', 'voice-producer'),
                  ('`visuals/hook_page.py` built: a fast montage (R1, P26)', 'art-director'), ('`render_video.py content/<folder> WORK --opening` made `WORK/opening-test.mp4`', 'render-engineer'),
                  ('Fresh opening review (`review.py launch opening content/<folder>`)', 'render-engineer')):
    expect(eng.agent_for(T4B, text) == who, f'4b box "{text[:40]}" should go to {who}, got {eng.agent_for(T4B, text)}')
expect('voice-producer' in eng.agent_for(T4B) and 'art-director' in eng.agent_for(T4B) and 'render-engineer' in eng.agent_for(T4B), 'the section title alone must name all three agents')
expect(eng.agent_for('Voice (gate 8)', 'anything') == 'voice-producer', 'other sections are matched by title as before')

TPL = (ROOT / 'content/_template/status.md').read_text()
def make(d, name, upto=4.0, folder_files=()):
    """A scratch video whose status.md is the template with every box up to section `upto` ticked."""
    v = d / name; (v / 'audits').mkdir(parents=True); (v / 'voice').mkdir()
    out, sec = [], None
    for l in TPL.splitlines():
        h = eng.re.match(r'## (\d+)([a-z]?)\.', l)
        if h: sec = int(h.group(1)) + (0.5 if h.group(2) else 0)
        out.append(l.replace('- [ ]', '- [x]') if sec is not None and sec <= upto else l)
    (v / 'status.md').write_text('\n'.join(out).replace('<folder>', name).replace('<slug>', name[11:]).replace('<stage>', 'script').replace('<who / what>', 'x') + '\n')
    return v
def snapshot(*vs): return dict(settings=dict(eng.DEFAULTS), wip=1, ready_to_upload=[], videos=[dict(eng.video_state(v), spent=0) for v in vs], formula=dict(of=0, eli5=0), queue_albert=[])

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / '_template').mkdir(); shutil.copy(ROOT / 'content/_template/status.md', d / '_template/status.md'); eng.CONTENT = d
    # ---- 2. status behind the work
    v = make(d, '2026-01-02-behind', upto=4.0)           # section 4b (opening) is the first open box
    st = eng.video_state(v); expect(not st.get('behind'), f'no later files: nothing is behind: {st.get("behind")}')
    (v / 'voice/body.wav').write_bytes(b'x'); (v / 'audits/2026-12-17_listen_body.md').write_text('x')
    st = eng.video_state(v); b = st.get('behind')
    expect(b and b['label'] == '4b' and any('listen_body' in f for f in b['files']), f'a body listen report with section 4b open must be behind the work: {b}')
    # (17 Dec 2026) an untracked voice/body.wav alone is NOT evidence (a clean clone would build a different board)
    expect(not any('body.wav' in f and 'media.json' not in f for f in b['files']), f'an untracked body.wav must not count as evidence: {b}')
    items = eng.brake_items(snapshot(v))[0]
    stops = [i for i in items if i['code'] == 'status-behind-the-work']
    expect(len(stops) == 1 and stops[0]['level'] == 'STOP' and stops[0]['video'] == v.name and '4b' in stops[0]['message'], f'no STOP naming the lagging section: {stops}')
    expect(eng.moves(snapshot(v))[v.name]['held'], 'a video behind its work must be held (no step offered)')
    v2 = make(d, '2026-01-03-ahead', upto=7.0); (v2 / 'voice/body.wav').write_bytes(b'x')
    expect(not eng.video_state(v2).get('behind'), 'a video whose open box is at the voice stage or later is not behind a body.wav')
    # (19 Dec 2026) the body voice may run beside the pictures: voice evidence with the first open box in section 6 is not behind
    vp = make(d, '2026-01-06-parallel', upto=5.0); (vp / 'audits/2026-12-19_listen_body.md').write_text('x')
    bp = eng.video_state(vp).get('behind'); fo = eng.video_state(vp).get('box', '')
    expect(not bp, f'a body listen report while the pictures (section 6) are open must not be behind (voice beside pictures): {bp} {fo}')
    (vp / 'media.json').write_text(json.dumps({'files': {'previews/full-v1-phone-720p.mp4': {'sha256': 'a', 'size': 1}}}))
    bq = eng.video_state(vp).get('behind'); expect(bq and any('full-v1' in f for f in bq['files']), f'a full render while the pictures are open is still behind: {bq}')
    v3 = make(d, '2026-01-04-render', upto=6.0); (v3 / 'media.json').write_text(json.dumps({'files': {'previews/full-v2-phone-720p.mp4': {'sha256': 'a', 'size': 1}}}))
    b3 = eng.video_state(v3).get('behind'); expect(b3 and any('full-v2' in f for f in b3['files']), f'a full render in media.json with section 7 open must be behind: {b3}')
    # ---- 3. the brief
    v4 = make(d, '2026-01-05-brief', upto=4.0); (v4 / 'handoff').mkdir(); (v4 / 'brief.md').write_text('# Brief\n')
    (v4 / 'handoff/01-scriptwriter-to-art-director.md').write_text('# Handoff 1: scriptwriter to art-director\nPICTURES NOTE ONE\n')
    (v4 / 'handoff/_note.md').write_text('template\n')
    def brief_for(*args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): eng.brief(snapshot(v4), list(args))
        return buf.getvalue()
    card = (ROOT / 'learning/agents/voice-producer.md').read_text().splitlines()
    first = next(l for l in card if l.startswith('- '))
    out = brief_for('voice-producer', v4.name)
    expect('## Your lessons' in out and first[:60] in out, f'the brief for voice-producer lacks its lesson card text: {out[:300]}')
    expect('PICTURES NOTE ONE' not in out and 'none addressed to voice-producer' in out, 'a handoff note addressed to the art-director was shown to the voice-producer')
    out = brief_for('art-director', v4.name)
    expect('PICTURES NOTE ONE' in out, 'the handoff note addressed to art-director was not shown to the art-director')
    expect(len([l for l in out.split('## Your lessons')[1].split('## Last handoff')[0].splitlines() if l.strip()]) <= 13, 'the lessons block is longer than 12 lines')
    expect(len(out.split('## Rules for this stage')[0].split()) <= 800, 'the brief above the rules block is over 800 words')      # 23 Dec 2026: the rules block is printed whole after it (docs/RULES_KB.md)

# ---- 3b. the same limit on the REAL brief of a real video (23 Dec 2026: the fixture passed while SpaceX's scriptwriter brief stood at 1,009 words)
for who in ('scriptwriter', 'voice-producer', 'art-director', 'render-engineer'):
    out = subprocess.run([sys.executable, 'scripts/engine.py', 'brief', who, '2026-12-17-spacex-filings-story'], cwd=ROOT, capture_output=True, text=True, timeout=300).stdout
    n = len(out.split('## Rules for this stage')[0].split())
    expect('## Rules for this stage' in out and n <= 800, f'the real SpaceX brief for {who}: {n} words above the rules block (limit 800)')

# ---- 4. approve.py in a scratch repo
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
try:
    shutil.copytree(ROOT / 'scripts', S / 'scripts', ignore=shutil.ignore_patterns('__pycache__')); (S / 'memory').mkdir(); (S / 'ops').mkdir(); (S / 'content/x').mkdir(parents=True)
    ASKS = ('- id: "open-q"\n  ask: "Is it right?"\n  raised: "2026-12-14"\n  why: "w"\n  unblocks: "u"\n  status: "open"\n  blocks: "now"\n  default: "(ours) yes"\n  source: "content/x/status.md"\n  video: "x"\n  covers: "Albert approved the opening"\n'
            '\n- id: "other-q"\n  ask: "Other?"\n  raised: "2026-12-14"\n  why: "w"\n  unblocks: "u"\n  status: "open"\n  blocks: "now"\n  default: "(ours) yes"\n  source: "content/x/status.md"\n')
    (S / 'ops/asks.yaml').write_text(ASKS)
    PAGE = '# s\n\n## 4b. Opening\n- [ ] Fresh opening review done by an agent\n- [x] Hook voiced already\n- [ ] **Albert approved the opening** (date; his own words only tick this box)\n- [ ] Something after\n'
    st = S / 'content/x/status.md'; st.write_text(PAGE)
    def ap(*a): return subprocess.run([sys.executable, 'scripts/approve.py', *a], cwd=S, capture_output=True, text=True, timeout=120)
    def rec(*x): return ap('record', 'content/x', '--box', 'Albert approved the opening', '--words', 'Yes, v4 is good', '--source', 'chat, 16 Dec 2026 20:33 ET', *x)
    r = rec(); expect(r.returncode != 0 and 'Fresh opening review' in r.stderr and '--overtakes' in r.stderr, f'record jumped over an open agent box: {r.stderr[-300:]}')
    expect('**Albert (' not in st.read_text() and not (S / 'memory/APPROVALS.md').exists(), 'a refused record changed the page or the ledger')
    r = rec('--ask', 'no-such-ask'); expect(r.returncode != 0 and 'no such id' in r.stderr and 'matched' not in r.stderr, f'an unknown --ask id was accepted: {r.stderr[-200:]}')
    r = rec('--overtakes', '--ask', 'open-q'); t = st.read_text()
    expect(r.returncode == 0, f'--overtakes record failed: {r.stderr[-300:]}')
    expect('- [x] **Albert approved the opening**' in t and '- [ ] Fresh opening review done by an agent [~] overtaken by Albert\'s word' in t, f'the earlier box was not marked overtaken (and left unticked): {t}')
    expect('- [ ] Something after' in t, 'a later box was touched')
    a = (S / 'ops/asks.yaml').read_text()
    expect('status: "answered"' in a.split('- id: "other-q"')[0] and 'answer: "Yes, v4 is good"' in a and 'answered: "' in a and a.count('status: "open"') == 1, f'--ask did not close exactly that ask: {a}')
    r = subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, "scripts"); import engine; print(len(engine.load_asks()), [x["status"] for x in engine.load_asks()])'], cwd=S, capture_output=True, text=True)
    expect("['answered', 'open']" in r.stdout, f'the closed ask file does not load: {r.stdout}{r.stderr}')
    # an open ask whose box is ticked is a WARN
    sys.path.insert(0, str(S / 'scripts'))
finally:
    shutil.rmtree(tmp, ignore_errors=True)
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); eng.CONTENT = d; (d / 'x').mkdir(); (d / 'x/status.md').write_text('## 4b. Opening\n- [x] **Albert approved the opening** **Albert (16 Dec 2026):** "Yes"\n- [ ] Fresh review\n')
    w = eng.ask_box_warns([dict(id='open-q', status='open', video='x', covers='Albert approved the opening'), dict(id='done', status='answered', video='x', covers='Albert approved the opening'),
                           dict(id='held', status='open', video='x', covers='Albert approved the opening', stop='approval-without-words'), dict(id='boxopen', status='open', video='x', covers='Fresh review')])
    expect([i['code'] for i in w] == ['ask-open-box-ticked'] and 'open-q' in w[0]['message'], f'WARN only for an open ask whose box is ticked (not answered, not a stop-ask, not an open box): {w}')

# ---- 5. the render gate
import subprocess as _sp
def fake(lines):
    def run(cmd, **kw): return _sp.CompletedProcess(cmd, 1 if any(l == 'FAIL' for l, _ in lines) else 0, json.dumps(dict(lines=lines)), '')
    return run
real = _sp.run
try:
    _sp.run = fake([('PASS', 'X: ok')]); r, out, line = contract_check.render_gate('v')
    expect(not r and not line, f'a clean contract check was refused: {out}')
    _sp.run = fake([('FAIL', 'LISTEN-BODY: the full listen-back of this body is not saved')]); r, out, line = contract_check.render_gate('v')
    expect(r and 'no override' in ' '.join(out), f'LISTEN-BODY FAIL did not refuse: {out}')
    r, out, line = contract_check.render_gate('v', 'for his own look at the pictures, the decision is open')
    expect(r, 'LISTEN-BODY FAIL was overridden by --for-albert-review (it must never be)')
    _sp.run = fake([('FAIL', 'ROUNDS-PICTURES: ALBERT\'S DECISION IS MISSING'), ('FAIL', 'PICTURES-REVIEW: x is unstamped')]); r, out, line = contract_check.render_gate('v')
    expect(r and '--for-albert-review' in ' '.join(out), f'ROUNDS / PICTURES-REVIEW FAIL did not refuse: {out}')
    r, out, line = contract_check.render_gate('v', 'short'); expect(r, 'a reason under 15 characters opened the gate')
    r, out, line = contract_check.render_gate('v', 'for his own look at the pictures, the decision is open')
    expect(not r and line.startswith('(Dated line,') and 'ROUNDS-PICTURES' in line and 'PICTURES-REVIEW' in line and 'section 6' in line, f'--for-albert-review gave no dated line for the showrunner: {out}')
    _sp.run = fake([('FAIL', 'LINES: x differs')]); r, out, line = contract_check.render_gate('v'); expect(not r, 'a FAIL outside the three families was refused (not in the spec)')
finally:
    _sp.run = real
src = (ROOT / 'pipeline/render/engine/render_video.py').read_text()
expect(src.index('contract_check.render_gate') < src.index('import plan_holds') and src.index("'--stills' in sys.argv") < src.index('contract_check.render_gate') and src.index("if '--opening' in sys.argv:\n    if not") < src.index('contract_check.render_gate'), 'render_video.py does not run the render gate after --stills / --opening and before filming')
p = subprocess.run([sys.executable, str(ROOT / 'pipeline/render/engine/render_video.py'), '--help'], capture_output=True, text=True, timeout=60)
expect(p.returncode == 0 and 'usage' in p.stdout and 'IndexError' not in p.stderr, f'render_video.py --help crashed: {p.stderr[-200:]}')
p = subprocess.run([sys.executable, str(ROOT / 'pipeline/render/engine/render_video.py')], capture_output=True, text=True, timeout=60)
expect(p.returncode != 0 and 'IndexError' not in p.stderr and 'usage' in (p.stdout + p.stderr), f'render_video.py with no arguments did not say usage: {p.stderr[-200:]}')

# ---- 6. close listen
rows = [dict(p=1, t0=10.0, dur=3.0, text='a'), dict(p=1, t0=13.0, dur=4.0, text='b'), dict(p=2, t0=17.0, dur=2.0, text='c')]
a, b = listen_check.close_window(rows[1], rows, 100.0); expect((a, b) == (12.0, 17.0), f'the clip should run +-1.0 s but stop at its passage edges: {(a, b)}')
mid = [dict(p=1, t0=0.0, dur=30.0, text='x'), dict(p=1, t0=30.0, dur=3.0, text='y'), dict(p=1, t0=33.0, dur=30.0, text='z')]
a, b = listen_check.close_window(mid[1], mid, 100.0); expect((a, b) == (29.0, 34.0), f'padding is not 1.0 s either side: {(a, b)}')
a, b = listen_check.close_window(dict(t0=0.4, dur=2.0), [], 2.9); expect((a, b) == (0.0, 2.9), f'the clip left the audio: {(a, b)}')
N = {'CUDA', 'Malachowsky', 'Krizhevsky'}
expect(spoken_forms.missing('It came after CUDA in 2006.', 'it came after Kuda in 2006', N) == [], '"Kuda" (a listed spelling variant of CUDA) was flagged')
expect(spoken_forms.missing('It came after CUDA in 2006.', 'it came after cootie in 2006', N) == ['name: CUDA'], '"cootie" was accepted as CUDA')
expect(spoken_forms.missing('Chris Malachowsky and Alex Krizhevsky.', 'Chris Malachowski and Alex Krzyzewski.', N) == [], 'Malachowski / Krzyzewski were flagged')
expect(spoken_forms.missing('Chris Malachowsky.', 'Chris Malachow.', N) == ['name: Malachowsky'], 'an unlisted spelling was accepted')
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d) / '2026-12-30-test'; (v / 'voice').mkdir(parents=True); (v / 'audits').mkdir()
    bs = v / 'voice/body_sentences.json'; bs.write_text(json.dumps([dict(text='NVIDIA listed on 22 January 1999.', t0=0, dur=3)])); sha = listen_check.sha16(bs)
    (v / 'audits/2026-12-17_listen_body.md').write_text(f'# L\n\nStamp: sentences body_sentences.json sha256 {sha}; model small.en; mode full\n')
    (v / 'audits/2026-12-17_listen_close.md').write_text(f'# C\n\nStamp: sentences body_sentences.json sha256 {sha}; model medium.en; mode close\n\n- 0:00.0 FORM? date: the 22nd of January\n  - heard: x\n- 0:09.5 FORM? name: CUDA\n')
    def run():
        o = []; contract_check.check_listen_body(v, lambda l, m: o.append((l, m))); return o
    o = run(); expect(any(l == 'WARN' and 'FORM?' in m for l, m in o), f'an unanswered FORM? line was not a WARN: {o}')
    (v / 'audits/2026-12-17_listen_close_answers.yaml').write_text(f'- t0: "0:00.0"\n  heard: "NVIDIA listed on the 22nd of January 1999"\n  reason: "re-heard on the finished video: said right"\n  sha: "{sha}"\n')
    o = run(); expect(any(l == 'WARN' and '0:09.5' in m and '0:00.0' not in m.split('answer each')[-1] for l, m in o), f'the answered line was not cleared (or the unanswered one was): {o}')
    (v / 'audits/2026-12-17_listen_close_answers.yaml').write_text(f'- t0: "0:00.0"\n  heard: "x"\n  reason: "short"\n- t0: "0:09.5"\n  heard: "CUDA"\n  reason: "said right on a re-listen"\n  sha: "0000000000000000"\n')
    o = run(); expect(any('2 date / name' in m for l, m in o), f'an answer with no real reason, or a stale sha, cleared a line: {o}')


# (17 Dec 2026) a status-behind-the-work STOP is listed only by an open ask with the same video and stop: "status-behind-the-work"
_it = dict(level='STOP', code='status-behind-the-work', video='v-x', box='**Albert decides** the pictures rounds (visual_review_prompt.md)')
_ok = dict(id='a1', status='open', stop='status-behind-the-work', video='v-x', covers='visual_review_prompt.md')
expect(eng.listed_ask(_it, [_ok]) == 'a1', 'status-behind STOP listed by its ask')
expect(eng.listed_ask(_it, [dict(_ok, video='other')]) == '', 'another video\'s ask does not list it')
expect(eng.listed_ask(_it, [dict(_ok, status='answered')]) == '', 'an answered ask does not list it')
expect(eng.listed_ask(_it, [dict(id='a1', status='open', video='v-x', covers='visual_review_prompt.md')]) == '', 'an ask without the stop key does not list it')
# (17 Dec 2026 review) the ask's `covers` phrase must be in the first open box's text, or the ask is about something else (same rule as approval-without-words)
expect(eng.listed_ask(_it, [dict(_ok, covers='some other box')]) == '', 'an ask whose covers phrase is not in the first open box must not list it')
expect(eng.listed_ask(_it, [{k: v for k, v in _ok.items() if k != 'covers'}]) == '', 'an ask with no covers phrase must not list it')
print('status-behind listing: ok')
print('\n'.join(fails) if fails else 'gate order test (audit of 17 Dec 2026): all good'); sys.exit(1 if fails else 0)
