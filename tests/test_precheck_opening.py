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
    assert names == ['opening_check', 'made_from', 'hook text_fit', 'contract voice', 'screens reviewed'] and not set(names) & set(WHOLE_FILM)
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
    for n in precheck.DOCS: shutil.copy(real / n, tmp_path / n)
    assert precheck.placeholders(tmp_path, {})[0] == 'PASS', precheck.placeholders(tmp_path, {})
    (tmp_path / 'brief.md').write_text((real / 'brief.md').read_text() + '\n1. <...>\n')
    assert precheck.placeholders(tmp_path, {})[0] == 'FAIL'
    assert 'placeholders' in [r[0] for r in precheck.checks(tmp_path, 'script')]


def test_a_pass_runs_status_sync_and_a_fail_does_not(tmp_path, monkeypatch):
    import status_sync
    v = tmp_path / 'content/v'; v.mkdir(parents=True); (v / 'script.md').write_text('a\n')
    git(tmp_path, 'init', '-q'); git(tmp_path, 'add', '-A'); git(tmp_path, 'commit', '-qm', 'x')
    monkeypatch.setattr(precheck, 'ROOT', tmp_path); monkeypatch.setenv('YS_PRECHECK_DIR', str(tmp_path / 'stamps'))
    seen = []; monkeypatch.setattr(status_sync, 'after', lambda f: seen.append(pathlib.Path(f).name))
    for result, want in (('FAIL', []), ('PASS', ['v'])):
        monkeypatch.setattr(precheck, 'run', lambda *a, **k: [('x', result, '', 0.0)])
        precheck.main([str(v), '--stage', 'script']); assert seen == want, (result, seen)


if __name__ == '__main__':
    import pytest
    sys.exit(pytest.main([__file__, '-q']))
