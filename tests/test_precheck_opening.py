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
    assert names == ['opening_check', 'made_from', 'hook text_fit', 'contract voice', 'screens reviewed', 'archive_sources', 'ai_disclosure'] and not set(names) & set(WHOLE_FILM)
    for n, fn, *_ in rows[:3]:
        s, d = fn(tmp_path, {'cut': None}); assert s == 'FAIL' and '--cut' in d, (n, s, d)


def test_opening_stamp_is_of_this_cut_and_covers_no_other_review(tmp_path, monkeypatch):
    v = tmp_path / 'content/v'; v.mkdir(parents=True); (v / 'script.md').write_text('a\n')
    git(tmp_path, 'init', '-q'); git(tmp_path, 'add', '-A'); git(tmp_path, 'commit', '-qm', 'x')
    monkeypatch.setattr(precheck, 'ROOT', tmp_path); monkeypatch.setenv('YS_PRECHECK_DIR', str(tmp_path / 'stamps'))
    cut = tmp_path / 'opening-test.mp4'; cut.write_bytes(b'one'); h = precheck.video_hash(v)
    def stamp(stage, **k):
        f = precheck.stamp_path(v, stage); f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(dict(result='PASS', hash=h, head='abc', when='now', **k)))
    for st in ('script', 'pictures', 'render'): stamp(st)
    ok, why = precheck.stamp_ok(v, 'opening', cut); assert not ok and '--stage opening --cut' in why, why
    for st in ('script', 'pictures', 'render'): precheck.stamp_path(v, st).unlink()
    stamp('opening', cut_sha=precheck.file_sha(cut))
    assert precheck.stamp_ok(v, 'opening', cut)[0]
    assert not any(precheck.stamp_ok(v, k)[0] for k in ('cold', 'fact', 'viewer', 'pictures'))
    cut.write_bytes(b'two'); assert not precheck.stamp_ok(v, 'opening', cut)[0]      # another film


def test_made_from_and_screen_review(tmp_path):
    v = tmp_path / 'v'; (v / 'visuals').mkdir(parents=True); (v / 'script.md').write_text('## Hook\n[x] a\n'); (v / 'visuals/hook_page.py').write_text('1\n')
    cut = tmp_path / 'opening-test.mp4'; cut.write_bytes(b'film')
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


if __name__ == '__main__':
    import pytest
    sys.exit(pytest.main([__file__, '-q']))
