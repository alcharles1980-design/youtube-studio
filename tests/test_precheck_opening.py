"""(30 Dec 2026) precheck --stage opening: the opening review needs the hook's own checks, not the whole-film pictures stage that cannot pass before the body voice.
And the script stage FAILs, with line numbers, on a brief / outline / metadata that still holds the template (the Marvell viewer test stopped on "<...>")."""
import json, pathlib, shutil, subprocess, sys, tempfile
T = pathlib.Path(__file__).resolve().parent; R = T.parent
sys.path.insert(0, str(R / 'scripts')); sys.path.insert(0, str(T)); sys.path.insert(0, str(R / 'pipeline/qa'))
import precheck, voice_check

WHOLE_FILM = ('frame_fill', 'plan_holds', 'variety_check', 'info_check', 'contract render', 'near_copy', 'scene_similarity')


def git(cwd, *a): return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=cwd, capture_output=True, text=True)


def test_opening_has_only_the_hooks_checks_and_fails_without_a_film(tmp_path):
    rows = precheck.opening_checks(tmp_path, {'cut': None})
    names = [r[0] for r in rows]
    assert names == [r[0] for r in precheck.checks(tmp_path, 'script')] + ['opening_check', 'made_from', 'hook text_fit', 'contract voice', 'screens reviewed', 'archive_sources', 'ai_disclosure']
    assert 'ai_tells' in names and not set(names) & set(WHOLE_FILM)
    for n, fn, *_ in [r for r in rows if r[0] in ('opening_check', 'made_from', 'hook text_fit')]:
        s, d = fn(tmp_path, {'cut': None}); assert s == 'FAIL' and '--cut' in d, (n, s, d)


def test_opening_stamp_is_of_this_cut_and_covers_no_other_review(tmp_path, monkeypatch):
    v = tmp_path / 'content/v'; v.mkdir(parents=True); (v / 'script.md').write_text('a\n')
    git(tmp_path, 'init', '-q'); git(tmp_path, 'add', '-A'); git(tmp_path, 'commit', '-qm', 'x')
    monkeypatch.setattr(precheck, 'ROOT', tmp_path); monkeypatch.setenv('YS_PRECHECK_DIR', str(tmp_path / 'stamps'))
    (v / 'voice').mkdir(); (v / 'voice/hook_mix.wav').write_bytes(b'mix 1'); (tmp_path / '.git/info/exclude').write_text('*.wav\n')
    cut = tmp_path / 'opening-test.mp4'; cut.write_bytes(b'one'); voice_check.write_record(cut, v, 'opening'); h = precheck.video_hash(v)
    def stamp(stage, **k):
        f = precheck.stamp_path(v, stage); f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(dict(result='PASS', hash=h, head='abc', when='now', **k)))
    for st in ('script', 'pictures', 'render'): stamp(st)
    ok, why = precheck.stamp_ok(v, 'opening', cut); assert not ok and '--stage opening --cut' in why, why
    for st in ('script', 'pictures', 'render'): precheck.stamp_path(v, st).unlink()
    stamp('opening', cut_sha=precheck.file_sha(cut))
    assert precheck.stamp_ok(v, 'opening', cut)[0]
    assert not any(precheck.stamp_ok(v, k)[0] for k in ('cold', 'fact', 'viewer', 'pictures'))
    (v / 'voice/hook_mix.wav').write_bytes(b'mix 2')      # voiced again: git does not see it, so the version hash is the same
    ok, why = precheck.stamp_ok(v, 'opening', cut); assert not ok and 'hook_mix.wav' in why, why
    (v / 'voice/hook_mix.wav').write_bytes(b'mix 1'); assert precheck.stamp_ok(v, 'opening', cut)[0]
    cut.write_bytes(b'two'); assert not precheck.stamp_ok(v, 'opening', cut)[0]      # another film


def test_made_from_and_screen_review(tmp_path):
    v = tmp_path / 'v'; (v / 'visuals').mkdir(parents=True); (v / 'script.md').write_text('## Hook\n[x] a\n'); (v / 'visuals/hook_page.py').write_text('1\n')
    cut = tmp_path / 'opening-test.mp4'; cut.write_bytes(b'film'); voice_check.write_record(cut, v, 'opening')
    s, d = precheck.made_from(v, {'cut': cut}); assert s == 'FAIL' and 'hook_mix.wav' in d, d      # a voice from somewhere else cannot be shown current
    (v / 'voice').mkdir(); (v / 'voice/hook_mix.wav').write_bytes(b'mix')
    voice_check.write_record(cut, v, 'opening')
    ctx = {'cut': cut}
    assert precheck.made_from(v, ctx)[0] == 'PASS'
    (v / 'visuals/hook_page.py').write_text('2\n'); s, d = precheck.made_from(v, ctx); assert s == 'FAIL' and 'hook_page.py' in d, d
    s, d = precheck.screens_reviewed(v, ctx); assert s == 'FAIL' and 'no current passing fact review' in d, d


def test_template_and_empty_fields_fail_with_line_numbers(tmp_path):
    for n in precheck.DOCS: shutil.copy(R / 'content/_template' / n, tmp_path / n)
    for n in precheck.DOCS: assert precheck.unfilled(tmp_path, n), n
    assert any(x.startswith('brief.md line 10: template placeholder <...>') for x in precheck.unfilled(tmp_path, 'brief.md'))
    s, d = precheck.placeholders(tmp_path, {}); assert s == 'FAIL' and 'brief.md line(s) 1,' in d and 'metadata.json line(s)' in d, d
    real = R / 'content/2026-12-17-spacex-filings-story'
    tmp_path = tmp_path / '2026-12-17-v'; tmp_path.mkdir()      # written before the template's sections were asked for
    for n in precheck.DOCS: shutil.copy(real / n, tmp_path / n)
    assert precheck.placeholders(tmp_path, {})[0] == 'PASS', precheck.placeholders(tmp_path, {})
    (tmp_path / 'brief.md').write_text((real / 'brief.md').read_text() + '\n1. <...>\n')
    assert precheck.placeholders(tmp_path, {})[0] == 'FAIL'
    assert 'placeholders' in [r[0] for r in precheck.checks(tmp_path, 'script')]


def test_a_pass_writes_no_tracked_file(tmp_path, monkeypatch):
    v = tmp_path / 'content/v'; v.mkdir(parents=True); (v / 'script.md').write_text('a\n'); (v / 'status.md').write_text('## 2. x\n- [ ] outline.md filled in\n'); (tmp_path / '.gitignore').write_text('stamps/\n')
    git(tmp_path, 'init', '-q'); git(tmp_path, 'add', '-A'); git(tmp_path, 'commit', '-qm', 'x')
    monkeypatch.setattr(precheck, 'ROOT', tmp_path); monkeypatch.setenv('YS_PRECHECK_DIR', str(tmp_path / 'stamps'))
    monkeypatch.setattr(precheck, 'run', lambda *a, **k: [('x', 'PASS', '', 0.0)])
    assert precheck.main([str(v), '--stage', 'script']) == 0
    assert git(tmp_path, 'status', '--porcelain').stdout == ''


def test_false_fails_and_holes_of_the_first_version(tmp_path):
    real = R / 'content/2026-12-17-spacex-filings-story'
    def put(day, **over):
        v = tmp_path / f'{day}-v'; v.mkdir(exist_ok=True)
        for n in precheck.DOCS: (v / n).write_text(over.get(n.split('.')[0], (real / n).read_text()))
        return v
    meta = json.loads((real / 'metadata.json').read_text())
    meta['structure']['twist_pct'] = None; meta['description'] = 'from <10 dollars to >5 dollars <https://www.sec.gov/x>'
    assert precheck.unfilled(put('2026-12-17', metadata=json.dumps(meta, indent=1)), 'metadata.json') == []
    for bad in ('<the main question>', 'TODO', 'a <...> b'):
        meta['title'] = bad; assert precheck.unfilled(put('2026-12-17', metadata=json.dumps(meta, indent=1)), 'metadata.json'), bad
    for n in ('brief', 'outline'):
        for text in ('', 'x\n'):
            assert precheck.unfilled(put('2026-12-30', **{n: text}), f'{n}.md'), (n, text)
        assert precheck.unfilled(put('2026-12-17', **{n: ''}), f'{n}.md')      # an empty file fails for an old video too
    assert any('TODO' in x for x in precheck.unfilled(put('2026-12-17', brief=(real / 'brief.md').read_text() + '\n<TODO the question>\n'), 'brief.md'))
    full = '## 1. Type and structure choices\nx\n## 2. Promise and question\nx\n## 4. Opening\nx\n## 5. Chapters as scenes\nx\n## The person the story is told through\nx\n## Money, plans and deals\nx\n## 6. Payoff\nx\n## Ending\nx\n'
    assert precheck.unfilled(put('2026-12-30', outline=full), 'outline.md') == []
    assert precheck.unfilled(put('2026-12-30', outline=full.replace('## Ending\nx\n', '## 7. Payoff and ending\n### Close\nx\n')), 'outline.md') == []
    for cut in ('## Ending\nx\n', '## 2. Promise and question\nx\n'):
        assert precheck.unfilled(put('2026-12-30', outline=full.replace(cut, '')), 'outline.md'), cut
    assert precheck.unfilled(put('2026-12-30', outline=full.replace('## Ending\nx\n', '## Ending\n\n')), 'outline.md')


def filled_brief():
    """The template with an answer in every field."""
    import re
    out = []
    for l in (R / 'content/_template/brief.md').read_text().split('\n'):
        m = re.match(r'((?:- )?\*\*.+?\*\*)', l)
        if l.startswith('# Brief'): out.append('# Brief: a real title')
        elif re.match(r'\d\. ', l): out.append(f'{l[0]}. Where does the money go, question {l[0]}?')
        elif m and 'After watching' not in l: out.append(m.group(1) + ' a real answer of the writer')
        elif m or l.startswith('## ') or not l: out.append(l)
    return '\n'.join(out) + '\n'


def test_a_brief_field_or_question_left_blank_is_not_filled(tmp_path):
    import re
    v = tmp_path / '2026-12-30-v'; v.mkdir(); brief = filled_brief()
    def put(text): (v / 'brief.md').write_text(text); return precheck.unfilled(v, 'brief.md')
    assert put(brief) == []
    for text in (re.sub(r'(?m)^(\d)\. .*$', r'\1.', brief), re.sub(r'(?m)^\d\. .*\n', '', brief), brief.replace('question 3?', 'question 1?').replace('3. ', '1. ')):
        assert any('three viewer questions' in x for x in put(text)), text
    tpl = (R / 'content/_template/brief.md').read_text()
    labels = [(m.group(1), m.group(2)) for m in re.finditer(r'(?m)^((?:- )?\*\*.+?\*\*)(.*)$', tpl) if 'After watching' not in m.group(1) and 'optional' not in m.group(1)]
    assert len(labels) == 12, labels
    for label, hint in labels:
        for blank in ('', '   ', precheck.TOKEN.sub('', hint), '\n### a heading only', ' (to do)', ' 1. 2.', ' ???', ' TBD'):
            assert put(brief.replace(label + ' a real answer of the writer', label + blank)), (label, blank)
    assert put(brief.replace('# Brief: a real title', '# Brief:'))
    m = tmp_path / '2026-12-17-v'; m.mkdir(); (m / 'metadata.json').write_text(json.dumps(dict(title='  ', structure={k: ' ' for k in precheck.STRUCTURE_FIELDS})))
    assert len(precheck.unfilled(m, 'metadata.json')) == 1 + len(precheck.STRUCTURE_FIELDS)
    o = (R / 'content/_template/outline.md').read_text()      # a section holding only the template's own lines, a sub-heading or a table's header is empty
    assert {'ending', 'money, plans'} <= set(precheck.missing('outline.md', o.split('\n'), o.split('\n')))


def test_known_wrong_words_on_the_hooks_screens_fail_the_opening(tmp_path):
    v = tmp_path / 'v'; (v / 'visuals').mkdir(parents=True); (v / 'script.md').write_text('## Hook\n[x] The bank kept the money for itself and told nobody about it.\n')
    fn = next(r[1] for r in precheck.opening_checks(v, {'cut': None}) if r[0] == 'ai_tells')
    assert fn(v, {})[0] == 'PASS', fn(v, {})
    (v / 'visuals/hook_page.py').write_text('PAGE = "<div>as always, the bank won</div>"\n')
    assert fn(v, {})[0] == 'FAIL', fn(v, {})


if __name__ == '__main__':
    import pytest
    sys.exit(pytest.main([__file__, '-q']))
