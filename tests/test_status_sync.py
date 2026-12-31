"""status_sync.py (30 Dec 2026: the STOP "status behind the work" held a video 45 minutes while the files existed): it ticks what a check proves, with the evidence;
it never ticks a box of Albert's, a "(no check)" box, a box whose check failed or is stale; a second run changes nothing; review.py save and step_done.sh call it."""
import json, os, pathlib, shutil, subprocess, sys
T = pathlib.Path(__file__).resolve().parent; R = T.parent
sys.path.insert(0, str(T))
from review_fixture import Scratch, git, sh

FILLED = R / 'content/2026-12-17-spacex-filings-story'
STATUS = """# Status

## 2. Story outline (gate 1b)
- [ ] outline.md filled in (promise, main question)
- [ ] A fresh agent read the outline and named the main question
- [ ] **Albert said yes** to the outline.md filled in (date)

## 3. Script
- [ ] Read aloud as one passage
- [ ] Every number, date, name and quote has its Sources line (document, date)
- [ ] P30 -> scene plan before any build (no check)

## 4. Script cold review (gate 4)
- [ ] Fresh fact-integrity review of the FINAL draft (after the last rewrite)

## 6. Pictures
- [ ] **art-director** PILOT_LESSONS 182 -> every picture labelled (shot_kind)
"""


def sync(S, *a, env=None):
    r = sh([sys.executable, 'scripts/status_sync.py', 'content/x', *a], S.S, env=dict(os.environ, YS_PRECHECK_DIR=str(S.tmp / 'stamps'), **(env or {})))
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def ticked(S): return [l for l in (S.c / 'status.md').read_text().splitlines() if l.startswith('- [x]')]


def scratch():
    S = Scratch(status_from=STATUS)
    for d in ('_template', 'topics'): shutil.copytree(R / 'content' / d, S.S / 'content' / d)
    for d in ('tests', 'projects', 'continuity'): shutil.copytree(R / d, S.S / d, ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy(FILLED / 'outline.md', S.c / 'outline.md'); S.commit('outline')
    return S


def test_ticks_only_what_a_check_proves_and_only_once():
    S = scratch()
    try:
        before = (S.c / 'status.md').read_text()
        out = sync(S, '--dry-run'); assert '1 box(es) would be ticked' in out and (S.c / 'status.md').read_text() == before, out
        (S.c / 'script.md').write_text((S.c / 'script.md').read_text() + '\n')
        out = sync(S); assert '0 box(es) ticked' in out and 'uncommitted' in out, out      # a moving file proves nothing
        git(S.S, 'checkout', '-q', '--', 'content/x/script.md')
        out = sync(S)
        rows = ticked(S)
        assert len(rows) == 1 and 'outline.md filled in (promise' in rows[0] and 'status_sync: outline.md: no template placeholder' in rows[0] and 'commit ' in rows[0], rows
        for why in ("Albert's box", 'no outline read saved', 'no machine-readable check', 'no saved fact review', 'marked "(no check)"', 'no precheck result for this version'):
            assert why in out, (why, out)
        once = (S.c / 'status.md').read_text()
        assert '0 box(es) ticked' in sync(S) and (S.c / 'status.md').read_text() == once
    finally: S.cleanup()


def test_an_unfilled_file_and_a_check_that_did_not_pass_stay_open():
    S = scratch()
    try:
        shutil.copy(R / 'content/_template/outline.md', S.c / 'outline.md'); S.commit('blank outline')
        h = sh([sys.executable, '-c', "import sys; sys.path.insert(0,'scripts'); import precheck; print(precheck.video_hash('content/x'))"], S.S).stdout.strip()
        d = S.tmp / 'stamps'; d.mkdir()
        def rec(status): (d / 'x.pictures.last.json').write_text(json.dumps(dict(stage='pictures', hash=h, head='abcdef12', ts=1, rows=[['shot_kind', status]])))
        rec('NOTE'); out = sync(S)
        assert not ticked(S) and 'outline.md is not filled in: outline.md line' in out and 'shot_kind NOTE' in out, out      # a NOTE is not a PASS
        rec('PASS'); sync(S)
        assert len(ticked(S)) == 1 and 'PILOT_LESSONS 182' in ticked(S)[0] and 'precheck pictures: shot_kind PASS' in ticked(S)[0]
    finally: S.cleanup()


def test_saving_a_review_ticks_its_box_and_a_stale_one_does_not():
    S = scratch()
    try:
        r = S.rv('launch', 'fact', 'content/x', '--draft', '1'); assert r.returncode == 0, r.stderr[-500:]
        rec = S.rec('fact'); (S.S / rec['report']).write_text(S.good_fact_report(r.stdout).replace('Findings: 1', 'Findings: 1\nREAL: 0'))
        r = S.rv('save', 'fact', 'content/x'); assert r.returncode == 0, r.stdout[-500:] + r.stderr[-500:]
        boxes = ' '.join(ticked(S))
        assert 'Fresh fact-integrity review of the FINAL draft' in boxes and 'fact_review' in boxes and 'Sources line' in boxes, r.stdout[-800:]
        S.commit('saved')
        (S.c / 'status.md').write_text(STATUS); (S.c / 'script.md').write_text((S.c / 'script.md').read_text().replace('## ', '## New: ', 1)); S.commit('script moved')
        out = sync(S); assert 'Fresh fact-integrity' not in ' '.join(ticked(S)) and 'did not read the files as they are now' in out, out
    finally: S.cleanup()


def test_step_done_commits_the_ticks():
    S = scratch()
    try:
        (S.S / 'sessions/active').mkdir(parents=True, exist_ok=True)
        bare = S.tmp / 'o.git'; sh(['git', 'init', '-q', '--bare', str(bare)], S.tmp)
        git(S.S, 'remote', 'add', 'origin', str(bare)); git(S.S, 'branch', '-M', 'main'); git(S.S, 'push', '-q', 'origin', 'main')
        git(S.S, 'checkout', '-q', '-b', 'work'); v = S.S / 'content/2026-12-30-y'; shutil.copytree(S.c, v); git(S.S, 'add', '-A'); git(S.S, 'commit', '-qm', 'video y')
        r = sh(['bash', 'scripts/step_done.sh', 'outline written'], S.S)
        head = git(S.S, 'show', 'origin/work:content/2026-12-30-y/status.md').stdout
        assert '- [x] outline.md filled in' in head, (r.stdout + r.stderr)[-1500:]
    finally: S.cleanup()


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
