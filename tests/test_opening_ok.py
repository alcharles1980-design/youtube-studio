"""The opening Albert approved (pipeline/qa/opening_ok.py): MOTION, UNIQUE and SHOTS findings about the hook pictures alone are a NOTE only while his yes to that
opening film stands and the opening has not changed. Each refusal has its own test. Every case runs in a scratch copy of the repo, with the commands a person uses."""
import hashlib, json, pathlib, shutil, subprocess, sys
import pytest
from PIL import Image
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
NAME = '2026-12-30-opening'
BOX = '**Albert approved the opening** (date; his own words only tick this box)'
MARK = 'opening approved by Albert'
SHORT, LONG, ZOOM = 'h00.0 is replaced after 2.00 s', 'scene picture h00.1', 'MOTION: h01.0 pushes in 1.5 times'
CUT = 'neighbouring passages must differ in framing or light'
HOOK = (SHORT, LONG, ZOOM)
PROBE = """import json, pathlib, sys
sys.path[:0] = ['pipeline/qa', 'scripts']
import variety_check, unique_images, shot_kind, opening_ok
v = pathlib.Path(sys.argv[1]).resolve(); w = pathlib.Path('WORK/pictures_t_work').resolve()
vf, vl = variety_check.run(v, work=w); uf, uw, _ = unique_images.run(v, work=w); sf, sw, _ = shot_kind.run(v)
print(json.dumps({'fail': vf + uf + [str(x) for x in shot_kind.split(sf)[0]], 'note': opening_ok.notes(vl + uw + sw)}))
"""


def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()


def picture(name, tone):
    return {'file': f'visuals/backgrounds/{name}.jpg', 'from_words': 'word', 'credit': 'ILLUSTRATION', 'shot': {'framing': 'wide', 'tone': tone, 'kind': 'photo', 'place': 'inside', 'angle': 'ground'},
            'setting': name, 'text': {'type': 'label', 'words': 'word', 'arrives_on': 'word'}}


class Repo:
    def __init__(self, d, tones=('warm', 'warm', 'cool'), last_hook=4.0, body_start=0.0, flash=False):
        self.d = d; self.v = d / 'content' / NAME
        for n in ('scripts', 'pipeline', '.claude/skills/capital-unwrapped-brand'): shutil.copytree(ROOT / n, d / n, ignore=shutil.ignore_patterns('__pycache__'))
        for n in ('channel/imagery_targets.json', 'ops/engine.json'): self.w(n, (ROOT / n).read_text())
        self.w('ops/asks.yaml', ''); self.w('evals/gate_log.csv', (ROOT / 'evals/gate_log.csv').read_text().split('\n')[0] + '\n')
        # hook pictures: (name, seconds, push). The body repeats the hook's three faults, so a body finding is always there to stay a FAIL.
        hook = [[('h_a', 2.0, 1.0), ('h_b', 6.5, 1.0)], [('h_c', 4.0, 1.5), ('h_d', last_hook, 1.0)]]
        body = [('b_a', 2.0, 1.0), ('b_b', 6.5, 1.0), ('b_c', 4.0, 1.5), ('b_d', 4.0, 1.0)]
        if flash: hook[1].insert(1, ('h_e', 0.5, 1.0))
        scenes, pages = [], {'hook.html': [], 'page.html': []}
        t = 0.0; seed = 0
        for p, (scene, page, pics) in enumerate((('h00', 'hook.html', hook[0]), ('h01', 'hook.html', hook[1]), ('b00', 'page.html', body))):
            if page == 'page.html': end, t = t, body_start
            for i, (name, dur, z) in enumerate(pics):
                seed += 1; self.image(f'{name}.jpg', seed)
                pages[page].append({'id': f'{scene}.{i}', 't0': t, 'dur': dur, 'add': [{'k': 'bgm', 'img': name, 't0': t, 'z': z}]}); t += dur
            scenes.append({'paragraph': p, 'scene': scene, 'headline': 'word', 'source_line': '', 'pictures': [picture(n, tones[p]) for n, _, _ in pics]})
        self.scenes = scenes
        self.w(f'content/{NAME}/visuals/SCENES.yaml', json.dumps({'scenes': scenes}))
        self.w(f'content/{NAME}/visuals/spec.py', "BUILDER = 'visuals/v5/build_scenes.py'\nHOOK_PARAGRAPHS = 2\nSPEC = []\n")
        self.w(f'content/{NAME}/visuals/v5/build_scenes.py', '# reads visuals/SCENES.yaml\n')
        self.w(f'content/{NAME}/visuals/imagery.json', '{"version": "v5"}')
        self.w(f'content/{NAME}/visuals/shots.json', json.dumps({q['file'].rsplit('/', 1)[1][:-4]: dict(q['shot'], setting=q['setting']) for sc in scenes for q in sc['pictures']}))
        self.w(f'content/{NAME}/visuals/hook_page.py', 'NUMBER_HOLDS = []\n')
        self.w(f'content/{NAME}/voice/lines.json', json.dumps([{'p': p, 'sec': 'Hook' if p < 2 else 'One', 'text': 'word'} for p in range(3)]))
        self.w(f'content/{NAME}/voice/hook_words.json', '[]')
        self.w(f'content/{NAME}/voice/hook_durs.json', json.dumps({'durs': [end]}))
        self.w(f'content/{NAME}/script.md', '# t\n\n## Hook\n[x] word\n')
        self.w(f'content/{NAME}/status.md', f'# Status\n\n## 4b. Opening\n- [ ] {BOX}\n')
        files = [{'path': f'visuals/backgrounds/{f.name}', 'sha256': sha(f)} for f in sorted((self.v / 'visuals/backgrounds').iterdir())]
        self.w(f'content/{NAME}/visuals/media_manifest.json', json.dumps({'files': files}))
        for page, beats in pages.items(): self.w(f'WORK/pictures_t_work/{page}', '<script>const BEATS=' + json.dumps(beats) + ';</script>')
        self.w('WORK/pictures_t_work/meta.json', json.dumps({'T0': end})); self.w('WORK/pictures_t_work/hook_meta.json', '{"T0": 0.0}')
        self.w('WORK/pictures_t/frame_fill.txt', f'video: {NAME}\n')
        self.film_record()
        for a in (['init', '-q'], ['add', '-A', 'content'], ['-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'film']): subprocess.run(['git', *a], cwd=d, check=True, capture_output=True)

    def w(self, rel, text):
        p = self.d / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)

    def image(self, name, seed):
        f = self.v / 'visuals/backgrounds' / name; f.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(np.random.default_rng(seed).integers(0, 255, (16, 16), np.uint8)).resize((160, 90), Image.NEAREST).convert('RGB').save(f, quality=95)

    def film_record(self):
        """what `pre_albert.py --opening` leaves under audits/ when it passes: the film's sha256 and what it was made from"""
        names = ('visuals/SCENES.yaml', 'visuals/hook_page.py', 'voice/hook_words.json', 'voice/hook_durs.json', 'visuals/media_manifest.json')
        self.w(f'content/{NAME}/audits/2026-12-30_pre_albert_opening.md', '# pre_albert opening: PASS (2026-12-30 10:00 ET)\n\n- video: x.mp4\n- sha256: ' + 'ab' * 32 + '\n'
               + ''.join(f'- input {n}: {sha(self.v / n)}\n' for n in names))

    def run(self, *argv): return subprocess.run([sys.executable, *argv], cwd=self.d, capture_output=True, text=True, timeout=600)

    def say(self, words='Okay, all good', *extra):
        r = self.run('scripts/approve.py', 'record', f'content/{NAME}', '--box', 'approved the opening', '--words', words, '--source', 'main chat, about the opening film', *extra)
        assert r.returncode == 0, r.stdout + r.stderr
        return r.stdout

    def look(self):
        self.w('probe.py', PROBE)
        r = self.run('probe.py', f'content/{NAME}')
        assert r.returncode == 0, r.stdout + r.stderr
        return json.loads(r.stdout.strip().split('\n')[-1])

    def edit(self, rel, fn): f = self.v / rel; f.write_text(fn(f.read_text()))


def has(lines, what): return any(what in x for x in lines)


def strict(r):
    got = r.look()
    assert not got['note'], got['note']
    for x in HOOK: assert has(got['fail'], x), (x, got['fail'])


@pytest.fixture(scope='module')
def base(tmp_path_factory):
    r = Repo(tmp_path_factory.mktemp('opening') / 'repo'); r.say()
    return r


@pytest.fixture
def approved(base, tmp_path):
    shutil.copytree(base.d, tmp_path / 'repo')
    r = object.__new__(Repo); r.d = tmp_path / 'repo'; r.v = r.d / 'content' / NAME; r.scenes = base.scenes
    return r


def test_the_approved_unchanged_opening_gets_a_note_and_the_body_stays_a_fail(approved):
    got = approved.look()
    for x in (*HOOK, CUT): assert has(got['note'], x) or x == CUT, (x, got)
    for x in HOOK: assert not has(got['fail'], x), (x, got['fail'])
    assert all(x.startswith('NOTE ' + MARK) and 'film abababababab' in x for x in got['note'])
    for x in ('b00.0 is replaced after 2.00 s', 'scene picture b00.1', 'MOTION: b00.2 pushes in 1.5 times'): assert has(got['fail'], x), (x, got['fail'])


def test_a_cut_between_two_hook_passages_is_a_note(approved):
    got = approved.look()
    assert has(got['note'], CUT) and not has(got['fail'], CUT), got


def test_a_cut_across_the_join_stays_a_fail(tmp_path):
    r = Repo(tmp_path / 'r', tones=('warm', 'warm', 'warm')); r.say()
    got = r.look()
    assert has(got['fail'], CUT) and not has(got['note'], CUT), got


def test_a_last_hook_picture_held_into_the_body_stays_a_fail(tmp_path):
    r = Repo(tmp_path / 'r', last_hook=2.0, body_start=0.2); r.say()
    got = r.look()
    assert has(got['fail'], 'h01.1 is replaced after 2.20 s'), got


def test_flashing_in_an_approved_opening_stays_a_fail(tmp_path):
    r = Repo(tmp_path / 'r', flash=True); r.say()
    got = r.look()
    assert has(got['fail'], 'flashing'), got


def test_no_yes_of_his_is_strict(tmp_path):
    strict(Repo(tmp_path / 'r'))


def test_a_topic_message_yes_alone_is_strict(tmp_path):
    r = Repo(tmp_path / 'r')
    r.w('go.py', "import sys; sys.path.insert(0,'scripts'); import approve\n"
        f"approve.ledger_add('30 Dec 2026', '{NAME}', {BOX!r}.replace('*',''), 'Yes go ahead', approve.TOPIC_SOURCE + 'chat; opening box', 'yes')\n")
    assert r.run('go.py').returncode == 0
    r.edit('status.md', lambda t: t.replace(f'- [ ] {BOX}', f'- [x] {BOX} **Albert (30 Dec 2026):** "Yes go ahead"'))
    said = r.run('scripts/approve.py', 'opening-version', f'content/{NAME}')
    assert said.returncode == 1 and 'topic-message' in said.stdout, said.stdout
    strict(r)


@pytest.mark.parametrize('flag', ['--no', '--not-yet'])
def test_a_later_no_or_not_yet_takes_it_back(approved, flag):
    approved.say('I will look again', flag)
    strict(approved)


def test_words_typed_on_the_page_without_a_ledger_row_are_strict(approved):
    (approved.d / 'memory/APPROVALS.md').unlink()
    strict(approved)


def test_a_ledger_row_typed_by_hand_without_the_page_is_strict(approved):
    approved.edit('status.md', lambda t: f'# Status\n\n## 4b. Opening\n- [ ] {BOX}\n')
    strict(approved)


@pytest.mark.parametrize('what', ['a hook scene', 'a hook picture', 'the hook timings', 'the hook page'])
def test_a_changed_opening_is_strict(approved, what):
    if what == 'a hook scene': approved.edit('visuals/SCENES.yaml', lambda t: t.replace('"headline": "word"', '"headline": "other"', 1))
    if what == 'a hook picture': approved.image('h_a.jpg', 99)
    if what == 'the hook timings': approved.edit('voice/hook_durs.json', lambda t: t + ' ')
    if what == 'the hook page': approved.edit('visuals/hook_page.py', lambda t: t + '# x\n')
    strict(approved)


def test_body_work_does_not_end_the_exception(approved):
    s = json.loads((approved.v / 'visuals/SCENES.yaml').read_text()); s['scenes'][2]['headline'] = 'new body words'
    approved.w(f'content/{NAME}/visuals/SCENES.yaml', json.dumps(s)); approved.image('b_d.jpg', 77)
    assert has(approved.look()['note'], ZOOM)


def test_what_cannot_be_read_is_strict(approved):
    (approved.v / 'voice/hook_words.json').unlink()
    strict(approved)


def test_a_yes_with_no_film_record_is_recorded_but_gets_no_exception(tmp_path):
    r = Repo(tmp_path / 'r')
    (r.v / 'audits/2026-12-30_pre_albert_opening.md').unlink()
    assert 'NOT recorded' in r.say()
    strict(r)


def test_a_yes_about_a_hook_that_changed_since_the_film_gets_no_exception(tmp_path):
    r = Repo(tmp_path / 'r')
    r.image('h_a.jpg', 99)
    assert 'h_a.jpg is not shown to be the picture' in r.say()
    strict(r)


def test_an_old_yes_gets_its_film_from_git_after_body_work(tmp_path):
    r = Repo(tmp_path / 'r')
    s = json.loads((r.v / 'visuals/SCENES.yaml').read_text()); s['scenes'][2]['headline'] = 'new body words'
    r.w(f'content/{NAME}/visuals/SCENES.yaml', json.dumps(s))
    assert 'recorded beside his yes' in r.say()
    assert has(r.look()['note'], ZOOM)


def test_the_commands_a_person_runs_print_the_note(approved):
    checked = json.loads(approved.run('pipeline/qa/contract_check.py', f'content/{NAME}', '--stage', 'render', '--json').stdout)['lines']
    notes = [m for l, m in checked if MARK in m]
    for x in (*HOOK, CUT): assert has(notes, x), (x, notes)
    fails = [m for l, m in checked if l == 'FAIL']
    for x in HOOK: assert not has(fails, x), (x, fails)
    assert has(fails, 'b00.0 is replaced after 2.00 s')
    approved.w('film.mp4', 'x')
    sent = approved.run('scripts/pre_albert.py', f'content/{NAME}', '--render', 'film.mp4', '--offline').stdout
    assert any(l.startswith('NOTE ' + MARK) and ZOOM in l for l in sent.split('\n')), sent[-3000:]
    assert not any(l.startswith('FAIL') and x in l for l in sent.split('\n') for x in HOOK), sent[-3000:]


if __name__ == '__main__': sys.exit(pytest.main([__file__, '-q']))
