"""Albert's recorded yes is read by the check its box runs (30 Dec 2026, SpaceX v7: SHOTS and PICTURES-REVIEW failed over points he had accepted, and SCENE-UNMEASURED could never
be measured or dropped). It counts only in the one written form, backed by the ledger row of THAT box, and no older than what it accepts; an agent's note never counts."""
import atexit, os, pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/qa'), str(ROOT / 'scripts')]
import approve, contract_check as cc, engine, imagery_plan as ip, shot_kind, versions

BOX = '**art-director** PILOT_LESSONS 182 -> every picture labelled; framing and kind rotate (shot_kind)'
SCENE_BOX = '**Albert** drops SCENE-UNMEASURED for this film'
ROUNDS = 'Pictures cold review by a fresh agent (pipeline/qa/visual_review_prompt.md); at most 7 rounds, then Albert decides'
CHANGED = '2026-12-20T01:00:00-05:00'


def git(d, *a, **env): subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, env=dict(os.environ, **env))


def label(box): return box.replace('**', '')[:90]      # as approve.py record cuts it


def film(box=BOX, day='20 Dec 2026', words='5. Its fine', ledger=True, ledger_box=None, at='03:00', after='', commit=True, scenes='scenes: []\n', source=None):
    """A video in its own git history (visuals last changed 20 Dec 01:00 ET) with one box of status.md carrying his word; approve.LEDGER points at its ledger."""
    d = pathlib.Path(tempfile.mkdtemp()); atexit.register(shutil.rmtree, d, ignore_errors=True); v = d / 'content/2026-12-21-x'; (v / 'visuals').mkdir(parents=True)
    (v / 'visuals/SCENES.yaml').write_text(scenes)
    (v / 'audits').mkdir(); (v / 'audits' / NM).write_text('Pictures review: FIX FIRST\n')
    (v / 'status.md').write_text(f'## 6. Pictures\n- [x] {box} **Albert ({day}):** "{words}"{after}\n' if words else f'## 6. Pictures\n- [x] {box} (showrunner: he is fine with it)\n')
    rounds = f'- [x] {ROUNDS} **Albert ({day}):** "{words}"\n' if words else f'- [ ] {ROUNDS}\n'
    (v / 'status.md').write_text((v / 'status.md').read_text() + rounds)
    source = source or f'chat, {day} {at} ET'
    approve.LEDGER = d / 'APPROVALS.md'
    row = lambda b: f'| {day} | {v.name} | {b} | "{words}" | yes | {source} |\n'
    approve.LEDGER.write_text(approve.HEAD + (row(label(ledger_box or box)) + row(label(ROUNDS)[:60] + ' [rounds when recorded: pictures=8]') if ledger and words else ''))
    git(d, 'init', '-q')
    if commit:      # the pictures report was saved on 18 Dec, the pictures last changed on 20 Dec
        git(d, 'add', 'content/2026-12-21-x/audits'); git(d, 'commit', '-qm', 'r', GIT_COMMITTER_DATE='2026-12-18T01:00:00-05:00')
        git(d, 'add', '-A'); git(d, 'commit', '-qm', 'x', GIT_COMMITTER_DATE=CHANGED)
    return v


ORDER_STEPS = [dict(t0=float(n), p=n, j=0, images=[f'i{n}'], number=True, number_style=None) for n in range(3)]


def findings():
    """the real v5 lines: three office passages in one light, number steps with no style, and one setting that comes back."""
    labels = {f'i{n}': dict(setting=('office one', 'office two', 'office one')[n], framing='wide', tone='warm') for n in range(3)}
    return shot_kind.v5_checks(ORDER_STEPS, labels, ip.targets(), layouts=[])


def shots(v):
    keep = shot_kind.run
    shot_kind.run = lambda *a, **k: (findings(), [], 'SHOTS: 3 pictures')
    out = []
    try: cc.check_r19(v, lambda l, m: out.append((l, m)))
    finally: shot_kind.run = keep
    return [(l, m) for l, m in out if 'SHOTS' in m or 'v5:' in m]


def fails(out): return [m for l, m in out if l == 'FAIL']


def test_shots_his_yes_takes_the_order_lines_and_only_those():
    none = fails(shots(film(words='')))
    assert any('office' in m for m in none) and any('number_style' in m for m in none) and any('used again' in m for m in none), none
    out = shots(film())
    assert [m for m in fails(out) if 'used again' not in m] == [] and len(fails(out)) == 1, out
    assert any(l == 'WARN' and 'Its fine' in m and 'accepted' in m for l, m in out), out


def test_shots_nothing_else_opens():
    n = len(fails(shots(film(words=''))))
    for why, how in [('typed by hand', dict(ledger=False)),
                     ('recorded for another box', dict(ledger_box='python3 pipeline/qa/contract_check.py (on trial)')),
                     ('on a box that does not name the check', dict(box='Backgrounds drawn')),
                     ('older than the picture plan', dict(day='19 Dec 2026')),
                     ('same day, said before the change', dict(at='00:30')),
                     ('a later not-yet', dict(after=' **Albert (20 Dec 2026, not yet):** "I will shortly"')),
                     ('history cannot date the plan', dict(commit=False))]:
        assert len(fails(shots(film(**how)))) == n, why      # one film at a time: film() sets the ledger
    v = film(day='21 Dec 2026'); (v / 'visuals/SCENES.yaml').write_text('scenes: [1]\n')
    assert len(fails(shots(v))) == n, 'plan changed and not committed after his word'


def test_builder_code_is_not_the_picture_plan():
    """merging main into SpaceX changes visuals/v5/*.py: the order he accepted has not moved, the screens may have."""
    v = film(); (v / 'visuals/v5').mkdir(); (v / 'visuals/v5/build_scenes.py').write_text('x = 1\n')
    assert len(fails(shots(v))) == 1
    assert [l for l, m in pictures(v)] == ['FAIL']


def test_precheck_agrees():
    import precheck
    keep = shot_kind.run
    shot_kind.run = lambda *a, **k: ([x for x in findings() if isinstance(x, shot_kind.Order)], [], 'i')
    try:
        assert precheck.shots(film(words=''))[0] == 'FAIL'
        assert precheck.shots(film())[0] == 'NOTE'
    finally: shot_kind.run = keep


NM = '2026-12-18_pictures_review_draft1.md'


def pictures(v, rounds=8, accepted=True, word='2026-12-20', state='stale', verdict=True):
    keep = versions.round_check, versions.review_status
    versions.round_check = lambda v_, kind, **k: {'rounds': rounds, 'limit': 7, 'ok': accepted or rounds < 7, 'accepted': accepted, 'word': (word, '5. Its fine') if accepted else None, 'decided': accepted}
    versions.review_status = lambda v_, key: {'file': pathlib.Path(NM), 'state': state, 'verdict': verdict, 'verdict_note': 't', 'note': ''}
    out = []
    try: cc.check_pictures_review(v, lambda l, m: out.append((l, m)))
    finally: versions.round_check, versions.review_status = keep
    return out


def test_pictures_review_agrees_with_review_py():
    v = film()
    assert [l for l, m in pictures(v)] == ['PASS']
    assert [l for l, m in pictures(v, state='current', verdict=False)] == ['PASS']
    assert [l for l, m in pictures(v, accepted=False)] == ['FAIL'], 'no word of his'
    assert [l for l, m in pictures(v, rounds=6)] == ['FAIL'], 'below the limit a new review is free'
    assert [l for l, m in pictures(film(day='17 Dec 2026'))] == ['FAIL'], 'older than the review'
    old = pictures(film(day='19 Dec 2026'))         # newer than the review, older than the picture change of 20 Dec
    assert [l for l, m in old] == ['FAIL'] and 'only a new word of his' in old[0][1], old


PIC = 'scenes:\n- paragraph: 0\n  scene: p0\n  year: 2009\n  pictures:\n  - {file: a.jpg, from_words: x%s}\n'


def events(v):
    (v / 'script.md').write_text('## Hook\n\nFalcon 1 failed three times.\n')
    import safety_check
    keep = safety_check.read_script
    safety_check.read_script = lambda f: ([('Hook', '', 'Falcon 1 failed three times.')], None)
    out = []
    try: cc.check_scene_events(v, lambda l, m: out.append((l, m)))
    finally: safety_check.read_script = keep
    return out


def test_scene_events_is_measured_or_says_how():
    out = events(film(words='', scenes=PIC % ''))
    assert [l for l, m in out] == ['FAIL'] and 'SCENE-UNMEASURED' in out[0][1] and '1 of 1' in out[0][1] and 'event: none' in out[0][1], out
    assert [l for l, m in events(film(words='', scenes=PIC % ', event: none'))] == ['PASS']
    assert [l for l, m in events(film(words='', scenes=PIC % ', event: {name: loss, words: [failed], from: 2008}'))] == ['PASS']
    for bad in ('{name: landing, words: [landed]}', '{name: loss, words: [failed], from: 2015}'):
        out = events(film(words='', scenes=PIC % f', event: {bad}'))
        assert [l for l, m in out] == ['FAIL'] and 'SCENE-EVENTS' in out[0][1], out


def test_scene_events_only_his_word_on_its_own_box_drops_it():
    box = SCENE_BOX
    assert [l for l, m in events(film(box=box, scenes=PIC % ''))] == ['WARN']
    assert [l for l, m in events(film(scenes=PIC % ''))] == ['FAIL'], 'his yes on the shot_kind box says nothing about this'
    assert [l for l, m in events(film(box=box, ledger=False, scenes=PIC % ''))] == ['FAIL']
    wrong = events(film(box=box, scenes=PIC % ', event: {name: landing, words: [landed]}'))
    assert [l for l, m in wrong] == ['FAIL'], 'a measured wrong picture is never dropped'


def test_pre_albert_reads_the_same_yes():
    """pre_albert.py refused the viewer test he had accepted (SpaceX v7, draft 3x) although contract_check passed it."""
    v = script_film(yes_day='20 Dec 2026', counts='cold=8 viewer=8', review_day='2026-12-19'); (v / 'film.mp4').write_bytes(b'x')
    code = ('import sys, runpy; sys.path[:0] = [{qa!r}, {sc!r}]\n'
            'import versions, pathlib, approve\n'
            'approve.LEDGER = pathlib.Path({ledger!r})\n'
            'versions.review_status = lambda f, key="fact_review": {{"file": pathlib.Path("2026-12-19_value_review_draft9.md"), "state": "stale", "stamp": "a", "now": "b", "verdict": True, "verdict_note": "t"}}\n'
            'versions.round_check = lambda f, k, **kw: {{"rounds": 8, "limit": 7, "ok": True, "accepted": ACC, "decided": ACC, "word": ("2026-12-20", "1. Yes")}}\n'
            'sys.argv = ["pre_albert.py", {v!r}, "--render", {film!r}]\n'
            'runpy.run_path({tool!r}, run_name="__main__")\n').format(qa=str(ROOT / 'pipeline/qa'), sc=str(ROOT / 'scripts'), v=str(v), film=str(v / 'film.mp4'), tool=str(ROOT / 'scripts/pre_albert.py'), ledger=str(approve.LEDGER))
    said = {acc: subprocess.run([sys.executable, '-c', code.replace('ACC', acc)], capture_output=True, text=True, timeout=600).stdout for acc in ('True', 'False')}
    assert 'VIEWER-TEST: 2026-12-19_value_review_draft9.md read script' in said['False'], said['False'][-2000:]
    assert 'VIEWER-TEST: 2026-12-19_value_review_draft9.md read script' not in said['True'] and 'Albert accepted the work' in said['True'], said['True'][-2000:]


def test_a_checks_name_typed_on_another_box_counts_for_nothing():
    spend = '**Albert approves** the voice spend of up to $2'
    note = ' (note by agent: SCENE-UNMEASURED and shot_kind still open)'
    n = len(fails(shots(film(words=''))))
    assert len(fails(shots(film(box=spend, after=note)))) == n
    assert [l for l, m in events(film(box=spend, after=note, scenes=PIC % ''))] == ['FAIL']
    assert [l for l, m in events(film(box=spend + ' and SCENE-UNMEASURED', scenes=PIC % ''))] == ['FAIL'], 'typed into the label before recording'
    assert [l for l, m in events(film(box=spend + ' (shot_kind) ' + SCENE_BOX, scenes=PIC % ''))] == ['FAIL']


def test_same_day_needs_a_readable_time():
    n = len(fails(shots(film(words=''))))
    for source in ('chat, 20 Dec 2026', 'chat 03:00 ET, 20 Dec 2026', 'chat, 20 Dec 2026 00:30 and 03:00 ET', 'chat, 20 Dec 2026 99:00 ET'):
        assert len(fails(shots(film(source=source)))) == n, source
    assert len(fails(shots(film(source='chat, 20 Dec 2026 03:00 ET, question 5')))) == 1


def test_a_time_is_never_taken_from_another_boxs_row():
    v = film(source='chat, 20 Dec 2026')       # same words, same day, no time on this box
    approve.LEDGER.write_text(approve.LEDGER.read_text() + f'| 20 Dec 2026 | {v.name} | Some other box | "5. Its fine" | yes | chat, 20 Dec 2026 03:00 ET |\n')
    assert [l for l, m in pictures(v, word='2026-12-20')] == ['FAIL']
    assert len(fails(shots(v))) > 1


COLD = 'Fresh agent with pipeline/qa/cold_review_prompt.md; at most 7 rounds, then Albert decides'


def script_film(yes_day='28 Dec 2026', counts='cold=7 viewer=0', review_day='2026-12-30', at='10:00', stamp=True):
    """Real engine, real rounds rule: the cold review and the viewer test share one box."""
    v = film(); (v / 'script.md').write_text('# a\n\n## Hook\n\nhello there.\n')
    approve.LEDGER.write_text(approve.HEAD + f'| {yes_day} | {v.name} | {COLD[:60]} [rounds when recorded: {counts}] | "I accept it" | yes | chat, {yes_day}{" " + at + " ET" if at else ""} |\n')
    (v / 'status.md').write_text(f'## 4. Script\n- [x] {COLD} **Albert ({yes_day}):** "I accept it"\n')
    sha = versions.sha(v / 'script.md') if stamp else '0' * 12
    (v / 'audits' / f'{review_day}_value_review_draft9.md').write_text(f'Script sha: {sha}\nViewer test: FIX FIRST\n')
    git(v, 'add', '-A'); git(v, 'commit', '-qm', 'r', GIT_COMMITTER_DATE=f'{review_day}T02:00:00-05:00')
    return v


def viewer(v, viewer_rounds=7, day='2026-12-27'):
    rows = [dict(video=v.name, kind=k, round=str(i), verdict='FIX FIRST', date='2026-12-27' if k == 'cold' else day) for k, n in (('cold', 7), ('viewer', viewer_rounds)) for i in range(1, n + 1)]
    keep = engine.gate_rows; engine.gate_rows = lambda: rows
    out = []
    try:
        cc.check_cold_viewer(v, lambda l, m: out.append((l, m)), 'voice')
        more = []; cc.check_rounds(v, lambda l, m: more.append((l, m)), ('viewer',))
    finally: engine.gate_rows = keep
    return [l for l, m in out if m.startswith('VALUE_REVIEW')], [l for l, m in more]


def test_his_yes_on_the_cold_rounds_never_passes_the_viewer_test():
    for stamp in (True, False):
        v = script_film(stamp=stamp)
        assert viewer(v, day='2026-12-30')[0] == ['FAIL'], 'seven viewer tests after a yes that decided only the cold review'
    assert viewer(script_film(), viewer_rounds=8, day='2026-12-30')[1] == ['FAIL'], 'the rounds rule of the viewer test itself'
    both = dict(yes_day='30 Dec 2026', counts='cold=7 viewer=7')
    assert viewer(script_film(**both))[0] == ['PASS'], 'he decided both, same day, after the review'
    assert viewer(script_film(at='', **both))[0] == ['FAIL'], 'same day, no time'
    assert viewer(script_film(at='01:00', **both))[0] == ['FAIL'], 'said before the review was committed'
    assert viewer(script_film(yes_day='29 Dec 2026', counts='cold=7 viewer=7'))[0] == ['FAIL'], 'older than the review'


def test_pictures_pack_reads_the_same_yes():
    import pictures_pack, near_copy, scene_similarity
    def pack(v):
        out = pathlib.Path(tempfile.mkdtemp()); atexit.register(shutil.rmtree, out, ignore_errors=True); (out / 'map.md').write_text('# map\n\nx\n')
        keep = shot_kind.run, near_copy.run, scene_similarity.run
        shot_kind.run = lambda *a, **k: ([x for x in findings() if isinstance(x, shot_kind.Order)], [], 'SHOTS: 3 pictures')
        near_copy.run = scene_similarity.run = lambda *a, **k: ([], [], 'x')
        try: pictures_pack.r19_into_map(out, out, v)      # the copy is not the real folder
        finally: shot_kind.run, near_copy.run, scene_similarity.run = keep
        return [l for l in (out / 'map.md').read_text().split('\n') if l.startswith('SHOTS')]
    assert pack(film(words=''))[0].startswith('SHOTS FAIL')
    got = pack(film()); assert len(got) == 1 and got[0].startswith('SHOTS NOTE') and 'Its fine' in got[0], got


def ledger(*rows): approve.LEDGER.write_text(approve.HEAD + ''.join(f'| {d} | 2026-12-21-x | {b} | "{w}" | {yn} | chat, {d} 03:00 ET |\n' for d, b, w, yn in rows))


ROUNDS_ROW = ROUNDS[:60] + ' [rounds when recorded: pictures=8]'


def test_a_yes_recorded_for_another_box_passes_nothing_on_any_day():
    v = film()      # the rounds box carries the words, but the only row is for another box (a day AFTER the review and the last picture change)
    ledger(('20 Dec 2026', 'Albert approves the voice spend of up to $2', '5. Its fine', 'yes'))
    assert [l for l, m in pictures(v)] == ['FAIL']
    v = script_film(yes_day='31 Dec 2026', counts='cold=7 viewer=7')
    ledger(('31 Dec 2026', 'Albert approves the voice spend of up to $2', 'I accept it', 'yes'))
    assert viewer(v)[0] == ['FAIL']
    assert engine.albert_word(f'{ROUNDS} **Albert (31 Dec 2026):** "I accept it"', v.name) is None, 'the box itself does not count it either'


def test_the_one_rule_needs_a_row_of_this_video_and_this_box_even_on_a_later_day():
    import his_word
    v = film(day='22 Dec 2026'); box = f'{ROUNDS} **Albert (22 Dec 2026):** "5. Its fine"'
    assert his_word.yes_for(v, box, ['visuals']), 'the pictures changed on the 20th, he said it on the 22nd'
    ledger(('22 Dec 2026', 'Albert approves the voice spend of up to $2', '5. Its fine', 'yes'))
    assert his_word.yes_for(v, box, ['visuals']) is None, 'the only row is for another box'
    ledger(('22 Dec 2026', ROUNDS_ROW, '5. Its fine', 'yes')); approve.LEDGER.write_text(approve.LEDGER.read_text().replace(v.name, '2026-12-22-y'))
    assert his_word.yes_for(v, box, ['visuals']) is None, 'the only row is for another video'


def test_the_same_short_yes_to_two_boxes_on_one_day_gets_two_rows():
    film(ledger=False)
    for box in ('Albert approves the script of this film', 'Albert approves the voice spend of up to $2'):
        assert approve.ledger_add('20 Dec 2026', '2026-12-21-x', box, 'Yes', 'chat') is True, box
    assert not approve.ledger_add('20 Dec 2026', '2026-12-21-x', 'Albert approves the voice spend of up to $2', 'Yes', 'chat'), 'the same box twice is one row'


def test_the_box_label_must_be_the_boxs_own_start():
    row = dict(box=ROUNDS_ROW)
    assert engine.row_names_box(row, ROUNDS + ' (asked 30 Dec 2026) **Albert (1 Dec 2026):** "x"')
    assert not engine.row_names_box(row, 'see the note: ' + ROUNDS), 'the label must come first'
    assert not engine.row_names_box(dict(box='Pictures cold review'), ROUNDS), 'a few words are not a label'
    assert not engine.row_names_box(dict(box=''), ROUNDS)


def test_a_later_no_and_a_time_to_come_count_for_nothing():
    v = film(); ledger(('20 Dec 2026', ROUNDS_ROW, '5. Its fine', 'yes'), ('20 Dec 2026', ROUNDS_ROW, 'no, not those', 'no'))
    assert [l for l, m in pictures(v)] == ['FAIL'], 'taken back in the ledger'
    import clock, datetime
    v = film(day='31 Dec 2026', source='chat, 31 Dec 2026 23:00 ET'); git(v, 'commit', '-qm', 'y', '--allow-empty')
    (v / 'visuals/SCENES.yaml').write_text('scenes: [1]\n'); git(v, 'add', '-A'); git(v, 'commit', '-qm', 'c', GIT_COMMITTER_DATE='2026-12-31T01:00:00-05:00')
    keep = clock.now
    try:
        clock.now = lambda: datetime.datetime(2026, 12, 31, 22, 0, tzinfo=clock.TZ)
        assert len(fails(shots(v))) > 1, 'a time that has not come yet'
        clock.now = lambda: datetime.datetime(2026, 12, 31, 23, 30, tzinfo=clock.TZ)
        assert len(fails(shots(v))) == 1
    finally: clock.now = keep


def test_his_yes_on_the_cold_review_alone_never_accepts_the_script():
    for n in (0, 6, 7):
        v = script_film(yes_day='30 Dec 2026', counts='cold=7 viewer=0')
        assert script_accepted(v, n)[0] is False, n
    v = script_film(yes_day='30 Dec 2026', counts='cold=7 viewer=7')
    assert script_accepted(v, 7)[0] is True


def script_accepted(v, viewer_rounds):
    rows = [dict(video=v.name, kind=k, round=str(i), verdict='FIX FIRST', date='2026-12-27') for k, n in (('cold', 7), ('viewer', viewer_rounds)) for i in range(1, n + 1)]
    (v / 'audits/2026-12-30_scorecard_draft9.md').write_text(f'Script sha: {versions.sha(v / "script.md")}\nVerdict: FIX FIRST\nScore: 60\n')
    git(v, 'add', '-A'); git(v, 'commit', '-qm', 's', '--allow-empty', GIT_COMMITTER_DATE='2026-12-30T02:00:00-05:00')
    keep = engine.gate_rows; engine.gate_rows = lambda: rows
    try: return cc.script_accepted(v)
    finally: engine.gate_rows = keep


def test_a_yes_said_before_the_report_was_saved_counts_for_nothing():
    v = script_film(yes_day='28 Dec 2026', counts='cold=7 viewer=7', review_day='2026-12-30')      # saved on the 30th
    old = v / 'audits/2026-12-19_value_review_draft9.md'                                          # named for its launch day
    (v / 'audits/2026-12-30_value_review_draft9.md').rename(old); git(v, 'add', '-A'); git(v, 'commit', '-qm', 'n', GIT_COMMITTER_DATE='2026-12-30T02:00:00-05:00')
    assert viewer(v)[0] == ['FAIL']


def edit(v, f, text='changed\n', when='2026-12-31T01:00:00-05:00'):
    p = v / f; p.parent.mkdir(exist_ok=True); p.write_text(text); git(v, 'add', '-A'); git(v, 'commit', '-qm', 'e', GIT_COMMITTER_DATE=when)


def test_a_film_drawn_in_code_loses_his_yes_when_the_code_changes():
    import his_word
    def code_film():
        v = film(); (v / 'visuals/SCENES.yaml').unlink(); git(v, 'add', '-A'); git(v, 'commit', '-qm', 'no plan file', GIT_COMMITTER_DATE=CHANGED)
        assert his_word.box_yes(v, 'shot_kind'); return v
    for f in ('visuals/spec.py', 'visuals/scenes.py', 'voice/sentences.json'):
        v = code_film(); edit(v, f, when='2026-12-21T01:00:00-05:00')
        assert his_word.box_yes(v, 'shot_kind') is None, f
    v = film(); edit(v, 'visuals/spec.py', when='2026-12-21T01:00:00-05:00')
    assert his_word.box_yes(v, 'shot_kind'), 'with SCENES.yaml the builder code is not the plan'
    v = code_film(); edit(v, 'voice/sentences.json', when='2026-12-21T01:00:00-05:00')
    assert [l for l, m in pictures(v)] == ['FAIL']


def test_a_script_edited_after_his_yes_needs_a_fact_review_of_the_new_text():
    v = script_film(yes_day='30 Dec 2026', counts='cold=7 viewer=7')
    assert viewer(v)[0] == ['PASS']
    edit(v, 'script.md', '# a\n\n## Hook\n\nanother line.\n')
    assert viewer(v)[0] == ['FAIL']
    (v / 'audits/2026-12-31_fact_review_draft9.md').write_text(f'Script sha: {versions.sha(v / "script.md")}\nScope: full\n')
    keep = versions.review_status
    versions.review_status = lambda f, k='fact_review': {'state': 'current', 'verdict': True, 'file': None} if k == 'fact_review' else keep(f, k)
    try: assert viewer(v)[0] == ['PASS'], 'his own exception of 18 Dec'
    finally: versions.review_status = keep


def test_a_stale_scorecard_is_current_accepted_only_for_a_yes_after_it_was_saved():
    for yes_day, want in (('30 Dec 2026', 'current-accepted'), ('29 Dec 2026', 'stale')):
        v = script_film(yes_day=yes_day, counts='cold=7 viewer=7')
        (v / 'audits/2026-12-19_scorecard_draft9.md').write_text(f'Script sha: {"0" * 12}\nVerdict: PASS\nScore: 90\nFact integrity: PASS\n')
        git(v, 'add', '-A'); git(v, 'commit', '-qm', 's', GIT_COMMITTER_DATE='2026-12-30T02:00:00-05:00')
        keep = versions.review_status, versions.verdict, engine.gate_rows
        engine.gate_rows = lambda: [dict(video=v.name, kind=k, round=str(i), verdict='FIX FIRST', date='2026-12-19') for k in ('cold', 'viewer') for i in range(1, 8)]
        versions.verdict = lambda k, t: (True, 't')
        versions.review_status = lambda f, k='fact_review': {'state': 'current', 'verdict': True, 'file': pathlib.Path('f.md')} if k == 'fact_review' else keep[0](f, k)
        try: assert keep[0](v, 'scorecard')['state'] == want, (yes_day, keep[0](v, 'scorecard'))
        finally: versions.review_status, versions.verdict, engine.gate_rows = keep


def test_an_old_yes_never_counts_on_a_box_it_was_not_recorded_for():
    """third review, finding-1: a word dated before 20 Dec counted on any box of the same video."""
    publish = '**Albert** final yes to publish this video **Albert (19 Dec 2026):** "Approved"'
    v = film(); ledger(('19 Dec 2026', 'Albert approved the opening', 'Approved', 'yes'))
    assert engine.albert_word(publish, v.name) is None
    assert engine.albert_word('**Albert approved the opening** **Albert (19 Dec 2026):** "Approved"', v.name), 'its own box still reads'
    (v / 'status.md').write_text(f'## 8. Publish\n- [x] {publish}\n')
    assert engine.hand_words(v) == [], 'a ticked box of his: its own approval-without-words STOP reports it'
    (v / 'status.md').write_text(f'## 8. Publish\n- [ ] {publish}\n')
    assert engine.hand_words(v) == [], 'the box open again: still his recorded word, and it needs no STOP'
    for page in (f'## 8. Publish\nnote: {publish}\n', f'## 8. Publish\n- [x] {publish.replace("Approved", "Never said")}\n'):
        (v / 'status.md').write_text(page); assert engine.hand_words(v), ('outside a box, or in no row of this video: typed by hand', page)
    (v / 'status.md').write_text(f'## 8. Publish\n- [x] {publish}\n')
    said = engine.put_right(v.name, f'- [x] {publish}')
    assert 'approve.py record content/' in said and '--again' in said and 'not this one' in said, said
    import shlex
    argv = shlex.split(said.split('python3 scripts/approve.py ')[1].split('; if not')[0].replace('<where and when he said it for this box>', 'chat, 19 Dec 2026'))
    argv[1] = str(v)
    keep = approve.folder_of; approve.folder_of = lambda a: v
    try: assert approve.main(argv) in (0, None)
    finally: approve.folder_of = keep
    assert engine.albert_word((v / 'status.md').read_text().split('- [x] ')[1], v.name), 'the command the STOP names puts it right'


def rule_on_pages(root, asks):
    """The rule, whatever he has answered: no word on a page is typed by hand; an open ask of 31 Dec has a box held (ticked, no counted word, an old word of his recorded
    elsewhere on it); an answered one is read by its box (a counted yes, or the box open again); and every held box with no counted word is one an open ask names."""
    keep = approve.LEDGER; approve.LEDGER = root / 'memory/APPROVALS.md'
    try:
        mine = [a for a in asks if a['id'] in ASKS]; named = [(a['video'], a['covers']) for a in asks if a['status'] == 'open' and a.get('stop') == 'approval-without-words']
        for p in root.glob('content/2026-*/status.md'):
            video = p.parent.name; assert engine.hand_words(p.parent) == [], p
            for line in p.read_text().splitlines():
                b = re.match(r'\s*- \[[xX]\] (.*)', line)
                if not (b and any(engine.held_elsewhere(video, line, m) for m in engine.WORD_FORM.finditer(line)) and not engine.albert_word(b.group(1), video)): continue
                if engine.ALBERT.search(b.group(1)): assert any(v == video and c in b.group(1) for v, c in named), ('held, and no open question to him names it', video, line[:120])
        for a in mine:
            lines = [l for l in (root / 'content' / a['video'] / 'status.md').read_text().splitlines() if re.match(r'\s*- \[.\] ', l) and a['covers'] in l]
            assert len(lines) == 1, (a['id'], lines)
            b = re.match(r'\s*- \[(.)\] (.*)', lines[0]); counted = engine.albert_word(b.group(2), a['video'])
            if a['status'] == 'open': assert b.group(1) in 'xX' and not counted and any(engine.held_elsewhere(a['video'], lines[0], m) for m in engine.WORD_FORM.finditer(lines[0])), (a['id'], lines[0][:120])
            else: assert counted or b.group(1) == ' ', ('answered, but its box neither counts his yes nor is open', a['id'], lines[0][:120])
    finally: approve.LEDGER = keep


def test_the_repos_own_pages_follow_the_rule():
    rule_on_pages(ROOT, engine.load_asks())


OPENING_FILES = ('script.md', 'visuals/hook_page.py', 'visuals/SCENES.yaml', 'visuals/scene.yaml', 'visuals/v5/graphics.yaml', 'visuals/v5/page.html', 'visuals/spec.py', 'visuals/shots.json',
                 'visuals/imagery_plan.json', 'visuals/media_manifest.json', 'voice/hook_durs.json', 'voice/hook_words.json', 'voice/hook_punch.json', 'voice/hook_sfx.json', 'voice/hook_gaps.json',
                 'voice/hook_sentences.json', 'voice/hook_joined_lines.json', 'voice/lines.json')


def opening_film():
    """a film with every file of the opening saved on 21 Dec and his yes of 25 Dec on the opening's rounds box"""
    v = film(); box = 'Opening review by a fresh agent; at most 7 rounds, then Albert decides'
    for f in (*OPENING_FILES, 'voice/new_input.json'):
        p = v / f; p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists(): p.write_text('first\n')
    (v / 'status.md').write_text(f'## 4b. Opening\n- [x] {box} **Albert (25 Dec 2026):** "Its good"\n')
    ledger(('25 Dec 2026', box[:60] + ' [rounds when recorded: opening=1]', 'Its good', 'yes'))
    git(v, 'add', '-A'); git(v, 'commit', '-qm', 'opening', GIT_COMMITTER_DATE='2026-12-21T01:00:00-05:00')
    assert approve.opening_yes(engine, v, v / 'audits' / NM), 'his yes covers the opening as saved'
    return v


def test_his_yes_on_the_opening_expires_when_anything_the_opening_is_built_from_changes():
    missed = []
    for f in OPENING_FILES:
        v = opening_film(); edit(v, f, when='2026-12-26T01:00:00-05:00')
        if approve.opening_yes(engine, v, v / 'audits' / NM): missed.append(f)
    assert not missed, missed


def test_a_new_input_of_the_render_reaches_the_opening_yes_by_itself():
    import voice_check
    keep = voice_check.RECORD_FILES['opening']; voice_check.RECORD_FILES['opening'] = keep + ['voice/new_input.json']
    try:
        v = opening_film(); edit(v, 'voice/new_input.json', when='2026-12-26T01:00:00-05:00')
        assert not approve.opening_yes(engine, v, v / 'audits' / NM)
    finally: voice_check.RECORD_FILES['opening'] = keep


ASKS = ('buffett-media-box-word', 'nvidia-topic-box-word', 'nvidia-opening-box-word')


def answered(how):
    """A copy of the pages, the ledger and ops/asks.yaml in which each of the three asks of 31 Dec still open is answered the proper way (approve.py record --ask):
    how = 'yes' (in new words) or 'no'. -> (root, the asks as they stand after it). approve.check must pass each page."""
    d = pathlib.Path(tempfile.mkdtemp()); atexit.register(shutil.rmtree, d, ignore_errors=True)
    shutil.copytree(ROOT / 'memory', d / 'memory'); (d / 'ops').mkdir(); shutil.copy(ROOT / 'ops/asks.yaml', d / 'ops/asks.yaml')
    for a in [x for x in engine.load_asks() if x['id'] in ASKS]:
        (d / 'content' / a['video']).mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / 'content' / a['video'] / 'status.md', d / 'content' / a['video'] / 'status.md')
    keep = approve.ROOT, approve.LEDGER, approve.folder_of, engine.ASKS
    approve.ROOT, approve.LEDGER, engine.ASKS = d, d / 'memory/APPROVALS.md', d / 'ops/asks.yaml'
    approve.folder_of = lambda x: d / 'content' / pathlib.Path(x).name
    try:
        for a in [x for x in engine.load_asks() if x['id'] in ASKS and x['status'] == 'open']:
            argv = ['record', a['video'], '--box', a['covers'], '--words', 'Yes it did' if how == 'yes' else 'No it did not', '--source', 'chat, the answer to the ask', '--overtakes']
            assert approve.main(argv + (['--ask', a['id']] if how == 'yes' else ['--no', '--ask', a['id']])) == 0, a['id']
        for p in sorted(d.glob('content/*/status.md')):
            assert approve.main(['check', p.parent.name]) == 0, (how, p.parent.name)
            assert engine.hand_words(p.parent) == [], (how, p.parent.name, engine.hand_words(p.parent))
        return d, engine.load_asks()
    finally: approve.ROOT, approve.LEDGER, approve.folder_of, engine.ASKS = keep


def test_any_real_answer_of_his_to_the_three_asks_passes_the_check():
    """fourth review, finding-2: a yes in new words, or a no, left the old word on the box "typed by hand" and the commit was refused."""
    for how in ('yes', 'no'): rule_on_pages(*answered(how))


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
