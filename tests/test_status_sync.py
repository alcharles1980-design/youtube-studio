"""status_sync.py REPORTS which open boxes a check proves and writes nothing (30 Dec 2026). Each refusal here fails when its guard is removed: the review of the first
version switched twelve off with every test still passing."""
import json, pathlib, subprocess, sys
T = pathlib.Path(__file__).resolve().parent; R = T.parent
sys.path.insert(0, str(R / 'scripts')); sys.path.insert(0, str(R / 'pipeline/qa')); sys.path.insert(0, str(T))
import pytest
import engine, precheck, status_sync as ss, versions, voice_check, pre_albert


def git(cwd, *a): return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=cwd, capture_output=True, text=True)


def commit(tmp_path): git(tmp_path, 'add', '-A'); git(tmp_path, 'commit', '-qm', 'c')


def video(tmp_path, files=None):
    v = tmp_path / 'content/2026-12-17-v'; (v / 'audits/_launch').mkdir(parents=True); (v / 'voice').mkdir(); (v / 'visuals').mkdir()
    for name, text in {'script.md': '## Hook\n[x] a\n', **(files or {})}.items():
        (v / name).parent.mkdir(parents=True, exist_ok=True); (v / name).write_text(text)
    git(tmp_path, 'init', '-q'); commit(tmp_path)
    return v


def left(fn, *a):
    with pytest.raises(ss.Left) as e: fn(*a)
    return str(e.value)


def fake_review(monkeypatch, v, tmp_path, text='x\nREAL: 0\n', state='current', verdict=True, saved=True, name='2026-12-30_r_draft1.md'):
    f = v / 'audits' / name; f.write_text(text); commit(tmp_path)
    monkeypatch.setattr(versions, 'review_status', lambda *a: dict(file=f, state=state, verdict=verdict, verdict_note='PASS'))
    monkeypatch.setattr(versions, 'tool_saved', lambda *a: (saved, 'not saved through review.py'))
    return f


@pytest.mark.parametrize('box', [ss.box_fact])
def test_a_review_box_needs_a_current_saved_committed_pass_with_no_real_finding(tmp_path, monkeypatch, box):
    v = video(tmp_path); c = ss.Ctx(v)
    fake_review(monkeypatch, v, tmp_path); assert 'REAL' in box(c)
    for kw, why in ((dict(state='stale'), 'did not read the files'), (dict(verdict=False), 'not a pass'), (dict(saved=False), 'not saved through'),
                    (dict(text='REAL: 2\n'), '2 REAL'), (dict(text='1. REAL, not cosmetic: wrong\n'), 'no "REAL: N" line')):
        fake_review(monkeypatch, v, tmp_path, **kw); assert why in left(box, c), kw
    fake_review(monkeypatch, v, tmp_path); (v / 'audits/2026-12-30_r_draft1.md').write_text('REAL: 0\nmore\n'); assert 'not committed' in left(box, c)


def test_viewer_and_cold_and_round_limit(tmp_path, monkeypatch):
    v = video(tmp_path); c = ss.Ctx(v)
    fake_review(monkeypatch, v, tmp_path, text='no real line\n'); assert 'PASS' in ss.box_viewer(c)
    fake_review(monkeypatch, v, tmp_path, verdict=False); assert 'not a pass' in left(ss.box_viewer, c)
    fake_review(monkeypatch, v, tmp_path)
    def gate(blocked, n): monkeypatch.setattr(engine, 'gate_decision', lambda *a: dict(blocked=blocked, rounds={'cold': n}, limit=3))
    gate([], 2); assert 'round 2 of 3' in ss.box_cold(c)
    gate([], 4); assert 'limit of 3' in left(ss.box_cold, c)
    gate(['cold'], 3); assert "Albert's now" in left(ss.box_cold, c)


def test_wording_needs_all_five_lists_empty(tmp_path):
    out = ''.join(f'{n} (x)\n\n' for n in ss.WORDING_LISTS)
    assert len(ss.WORDING_LISTS) == 5 and ss.wording_lists(out) == []
    for n in ss.WORDING_LISTS:
        assert ss.wording_lists(out.replace(f'{n} (x)\n', f'{n} (x)\n  a finding\n')) == [n]
    assert 'not printed' in ss.wording_lists(out.replace('TIME RUNS BACKWARDS', 'x'))[0]
    v = video(tmp_path, {'script.md': '# t\n\n## Money\n[p] In 2024 the firm sold it. Then in 2019 it bought it back.\n'})
    assert 'TIME RUNS BACKWARDS' in left(ss.box_ai_tells, ss.Ctx(v))


def test_sources_and_contract_script(tmp_path, monkeypatch):
    v = video(tmp_path, {'claims.yaml': 'scope: all\n'}); c = ss.Ctx(v)
    fake_review(monkeypatch, v, tmp_path)
    assert 'no VERIFY' in ss.box_sources(c)
    (v / 'script.md').write_text('That number is VERIFY.\n'); assert 'VERIFY mark' in left(ss.box_sources, c)
    c.cache['script'] = [('PASS', 'x')]; assert '0 FAIL' in ss.box_contract_script(c)
    c.cache['script'] = [('WARN', 'w')]; assert 'warnings handed to' in ss.box_contract_script(c)
    fake_review(monkeypatch, v, tmp_path, state='stale'); assert 'did not read' in left(ss.box_contract_script, c)      # warnings nobody was handed
    c.cache['script'] = [('FAIL', 'CLAIMS: bad')]; assert '1 FAIL' in left(ss.box_contract_script, c)
    (v / 'claims.yaml').write_text('scope: numbers\n'); c.cache['script'] = []; assert 'scope: all' in left(ss.box_contract_script, c)


def test_contract_lines_voice_and_timings(tmp_path):
    v = video(tmp_path); c = ss.Ctx(v)
    c.cache['script'] = [('PASS', 'R14: ok'), ('PASS', 'STORY: ok'), ('PASS', 'VALUE: ok')]
    assert 'R14 PASS' in ss.passes(c, 'R14')
    assert 'no "lead"' in left(ss.box_r27, c)
    (v / 'metadata.json').write_text('{"lead": "A"}'); assert 'lead: A' in ss.box_r27(c)
    c.cache['script'] = [('WARN', 'R14: unsure')]; assert 'unsure' in left(ss.passes, c, 'R14')
    assert 'no R27 line' in left(ss.passes, c, 'R27')
    assert 'no voice/lines.json' in left(ss.box_contract_voice, c)
    (v / 'voice/lines.json').write_text('[]'); c.cache['voice'] = [('WARN', 'LINES: not checked')]; assert 'not checked' in left(ss.box_contract_voice, c)
    c.cache['voice'] = [('PASS', 'LINES: ok'), ('FAIL', 'x')]; assert left(ss.box_contract_voice, c)
    c.cache['voice'] = [('PASS', 'LINES: ok')]; assert 'LINES PASS' in ss.box_contract_voice(c)
    assert 'no voice timings' in left(ss.box_contract_timings, c)
    (v / 'voice/sentences.json').write_text('[]'); c.cache['render'] = [('PASS', 'x')]; assert 'TIMINGS' in left(ss.box_contract_timings, c)
    c.cache['render'] = [('PASS', 'TIMINGS: ok')]; assert 'TIMINGS PASS' in ss.box_contract_timings(c)


def test_structure_words_and_filled_files(tmp_path):
    real = R / 'content/2026-12-17-spacex-filings-story'
    v = video(tmp_path, {n: (real / n).read_text() for n in precheck.DOCS}); c = ss.Ctx(v)
    assert 'codebook' in ss.box_structure(c)
    m = json.loads((v / 'metadata.json').read_text()); m['structure']['order'] = 'sideways'; (v / 'metadata.json').write_text(json.dumps(m))
    assert 'not a word of' in left(ss.box_structure, c)
    (v / 'outline.md').write_text(''); assert 'empty' in left(ss.filled, c, 'outline.md')
    assert 'no thing.md' in left(ss.filled, c, 'thing.md')


def test_a_precheck_row_counts_only_for_this_version_and_only_as_pass(tmp_path, monkeypatch):
    v = video(tmp_path); c = ss.Ctx(v)
    monkeypatch.setattr(precheck, 'ROOT', tmp_path); monkeypatch.setenv('YS_PRECHECK_DIR', str(tmp_path / 'stamps'))
    (tmp_path / '.git/info/exclude').write_text('*.jpg\nstamps/\n'); (v / 'visuals/a.jpg').write_bytes(b'1'); local = {}
    def rec(h, status):
        f = precheck.last_path(v, 'pictures'); f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(dict(stage='pictures', hash=h, head='abcdef12', ts=1, rows=[['shot_kind', status]], **local)))
    rec(precheck.video_hash(v), 'PASS'); assert 'kept no record' in left(c.precheck_rows, ['shot_kind'])
    local['local'] = precheck.local_sha(v); rec(precheck.video_hash(v), 'PASS'); assert 'shot_kind PASS' in c.precheck_rows(['shot_kind'])
    (v / 'visuals/a.jpg').write_bytes(b'2'); assert 'git does not see changed' in left(c.precheck_rows, ['shot_kind'])
    (v / 'visuals/a.jpg').write_bytes(b'1'); assert c.precheck_rows(['shot_kind'])
    rec('another', 'PASS'); assert 'no precheck result for this version' in left(c.precheck_rows, ['shot_kind'])
    rec(precheck.video_hash(v), 'NOTE'); assert 'shot_kind NOTE' in left(c.precheck_rows, ['shot_kind'])


def test_opening_review_is_proved_only_for_the_film_it_heard(tmp_path, monkeypatch):
    v = video(tmp_path, {'voice/hook_gaps.json': '[1]', 'visuals/hook_page.py': '1\n'}); c = ss.Ctx(v)
    (tmp_path / '.git/info/exclude').write_text('*.wav\n*.jpg\n*.mp4*\n'); (v / 'voice/hook_mix.wav').write_bytes(b'mix 1'); (v / 'visuals/bg.jpg').write_bytes(b'bg 1')
    cut = tmp_path / 'cut.mp4'; cut.write_bytes(b'film'); voice_check.write_record(cut, v, 'opening')
    f = fake_review(monkeypatch, v, tmp_path)
    def launch(film=cut): (v / 'audits/_launch' / (f.stem + '.json')).write_text(json.dumps(voice_check.film_facts(v, film)))
    assert 'does not say what its film was made of' in left(ss.box_opening, c)
    launch(None); assert 'does not say' in left(ss.box_opening, c)
    other = tmp_path / 'other.mp4'; other.write_bytes(b'x'); pathlib.Path(str(other) + '.inputs.json').write_text(pathlib.Path(str(cut) + '.inputs.json').read_text())
    launch(other); assert 'does not say' in left(ss.box_opening, c)      # the record of another film
    launch(); assert 'as they are now' in ss.box_opening(c)
    (v / 'voice/hook_mix.wav').write_bytes(b'mix 2'); launch()      # mixed again BEFORE the launch: the reviewer heard the old mix
    assert 'voice/hook_mix.wav' in left(ss.box_opening, c)
    (v / 'voice/hook_mix.wav').write_bytes(b'mix 1'); launch(); ss.box_opening(c)
    (v / 'voice/hook_gaps.json').write_text('[2]'); assert 'voice/hook_gaps.json' in left(ss.box_opening, c)
    (v / 'voice/hook_gaps.json').write_text('[1]'); (v / 'visuals/bg.jpg').write_bytes(b'bg 2'); assert 'pictures' in left(ss.box_opening, c)
    (v / 'visuals/bg.jpg').write_bytes(b'bg 1'); (v / 'voice/hook_mix.wav').unlink(); voice_check.write_record(cut, v, 'opening'); launch()
    assert 'not made with a voice file of this folder' in left(ss.box_opening, c)


def test_review_launch_keeps_the_films_own_record():
    """The wiring in review.py, run for real: what is stored is the film's record, not the folder as it stands at launch."""
    from review_fixture import Scratch
    S = Scratch()
    try:
        (S.c / 'voice').mkdir(); (S.S / '.git/info/exclude').write_text('*.wav\n*.mp4*\n'); (S.c / 'voice/hook_mix.wav').write_bytes(b'mix 1'); S.commit()
        cut = S.tmp / 'cut.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=64x64:d=2', '-y', str(cut)], check=True, timeout=60)
        voice_check.write_record(cut, S.c, 'opening'); (S.c / 'voice/hook_mix.wav').write_bytes(b'mix 2')      # mixed again after filming
        r = S.rv('launch', 'opening', 'content/x', '--draft', '1', '--cut', str(cut)); assert r.returncode == 0, r.stdout[-500:] + r.stderr[-800:]
        rec = S.rec('opening')
        assert rec['film_inputs'] == json.loads(pathlib.Path(str(cut) + '.inputs.json').read_text())['inputs'] and rec['film_inputs'] != voice_check.input_record(S.c, 'opening')
    finally: S.cleanup()


def test_pre_albert_record_is_judged_by_what_it_read(tmp_path):
    v = video(tmp_path, {'visuals/hook_page.py': '1\n', 'brief.md': 'After watching, the viewer can explain\n1. a\n', 'claims.yaml': 'scope: all\n', 'voice/lines.json': '[1]',
                         'outline.md': 'o\n', 'metadata.json': '{}', 'research/own.py': '1\n'}); c = ss.Ctx(v)
    (tmp_path / '.git/info/exclude').write_text('*.wav\n*.jpg\n'); (v / 'voice/hook_mix.wav').write_bytes(b'm'); (v / 'visuals/bg.jpg').write_bytes(b'1')
    assert 'no pre_albert' in left(ss.box_pre_albert, c)
    film = tmp_path / 'f.mp4'; film.write_bytes(b'x'); voice_check.write_record(film, v, 'opening')
    def record(passed=True, read=True, text='t'):
        pre_albert.save_record(v, film, 'opening', text, passed, pre_albert.judged(v, 'opening', film) if read else ()); commit(tmp_path)
    record(False); assert 'not a PASS' in left(ss.box_pre_albert, c)
    record(read=False); assert 'does not say what it judged' in left(ss.box_pre_albert, c)
    record(text='NOTE WARN: --offline: x was NOT checked'); assert '--offline' in left(ss.box_pre_albert, c)
    record(); assert 'inputs it recorded are unchanged' in ss.box_pre_albert(c)
    for name in ('visuals/hook_page.py', 'brief.md', 'claims.yaml', 'voice/lines.json', 'outline.md', 'metadata.json', 'research/own.py', 'voice/hook_mix.wav', 'visuals/bg.jpg'):
        old = (v / name).read_bytes(); record(); (v / name).write_bytes(old + b'\n2. b\n'); commit(tmp_path)      # changed after: the record's own commit date says nothing
        assert 'judged another version' in left(ss.box_pre_albert, c), name
        (v / name).write_bytes(old); commit(tmp_path)
    (v / 'visuals/bg.jpg').write_bytes(b'new'); record()      # the film was made with the OLD picture: the record was written after the picture moved
    assert 'the film it judged' in left(ss.box_pre_albert, c)


# every box below begins like a rule, so only the guard named beside it can refuse it
STATUS = """# Status

## 2. Story outline
- [ ] outline.md filled in (promise)
- [ ] outline.md filled in, then Albert's yes
- [ ] outline.md filled in (no check)
- [ ] outline.md filled in (asked 30 Dec 2026)
- [ ] A box no rule knows
- [ ] outline.md filled in (promise) - NOT ticked: another ending first
- [x] outline.md filled in already

## Notes
- [ ] outline.md filled in (promise)
"""


def test_no_rule_calls_the_pictures_review_provable(tmp_path):
    assert not any(__import__('re').match(rx, 'Pictures cold review by a fresh agent (x)') for rx, _ in ss.RULES)


def test_the_report_names_lines_and_writes_nothing(tmp_path):
    v = video(tmp_path, {'status.md': STATUS, 'outline.md': (R / 'content/2026-12-17-spacex-filings-story/outline.md').read_text()})
    rows = ss.report(v)
    assert [r[1] for r in rows] == [4, 5, 6, 7, 8, 9], rows
    assert [r[0] for r in rows] == [True, False, False, False, False, False], rows
    assert 'left it open' in rows[5][4]
    assert rows[0][4].startswith('- [x] outline.md filled in (promise) (') and 'status_sync: ' in rows[0][4] and 'commit ' in rows[0][4], rows[0][4]
    assert "Albert's box" in rows[1][4] and '(no check)' in rows[2][4] and 'put to Albert' in rows[3][4], rows
    ss.main([str(v)])
    assert (v / 'status.md').read_text() == STATUS and git(tmp_path, 'status', '--porcelain').stdout == ''
    (v / 'script.md').write_text('moving\n'); r = ss.report(v)[0]; assert r[0] is False and 'uncommitted' in r[4], r
    assert ss.main([str(v), '--branch']) == 2


def test_saving_a_review_leaves_status_alone():
    from review_fixture import Scratch, STATUS as S_STATUS
    S = Scratch()
    try:
        r = S.rv('launch', 'fact', 'content/x', '--draft', '1'); assert r.returncode == 0, r.stderr[-500:]
        rec = S.rec('fact'); (S.S / rec['report']).write_text(S.good_fact_report(r.stdout).replace('Findings: 1', 'Findings: 1\nREAL: 0'))
        r = S.rv('save', 'fact', 'content/x'); assert r.returncode == 0, r.stdout[-500:] + r.stderr[-500:]
        assert (S.c / 'status.md').read_text() == S_STATUS
    finally: S.cleanup()


if __name__ == '__main__':
    sys.exit(pytest.main([__file__, '-q']))
