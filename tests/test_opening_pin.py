"""The opening Albert approved, pinned (pipeline/qa/opening_pin.py): the render uses the film's own hook_v.mp4 and hook page, so the MOTION, UNIQUE and SHOTS findings
about the hook pictures alone are a NOTE. A pin is written only for the film he was sent, and anything changed or missing means no exception. Each refusal has its
own test. Every case runs in a scratch copy of the repo, with the commands a person uses; only the Hugging Face upload and download are replaced."""
import hashlib, json, os, pathlib, shutil, subprocess, sys, time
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
import variety_check, unique_images, shot_kind, opening_pin
v = pathlib.Path(sys.argv[1]).resolve(); w = pathlib.Path('WORK/pictures_t_work').resolve()
vf, vl = variety_check.run(v, work=w); uf, uw, _ = unique_images.run(v, work=w); sf, sw, _ = shot_kind.run(v)
print(json.dumps({'fail': vf + uf + [str(x) for x in shot_kind.split(sf)[0]], 'note': opening_pin.notes(vl + uw + sw)}))
"""
PIN = """import pathlib, shutil, sys
sys.path[:0] = ['pipeline/qa', 'scripts']
import opening_pin
opening_pin.upload = lambda f, dest: (pathlib.Path('hub', dest).parent.mkdir(parents=True, exist_ok=True), shutil.copyfile(f, pathlib.Path('hub', dest)))
opening_pin.download = lambda dest: str(pathlib.Path('hub', dest))
sys.exit(opening_pin.main(sys.argv[1:]))
"""
# the render's own heavy tools, replaced: filming draws a test pattern (the body's differs from the hook's), the voice checks pass
SHOOT = """import pathlib, subprocess, sys
page, out = pathlib.Path(sys.argv[1]), sys.argv[2]
open(page.parent / 'filmed.log', 'a').write(page.name + '\\n')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', ('testsrc2' if page.name == 'hook.html' else 'smptebars') + '=size=128x72:rate=30', '-frames:v', '45',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', out], check=True)
"""


def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()


def film(out, word=False, frames=60):
    """a hook film; word=True: another take that differs only in one small patch (one changed word on a card)"""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=size=128x72:rate=30', '-vf', 'drawbox=x=8:y=8:w=12:h=4:color=white:t=fill' if word else 'null',
                    '-frames:v', str(frames), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(out)], check=True)


def opening_test(parts, hook_v='hook_v.mp4'):
    """what render_video.py --opening leaves: the hook's picture stream copied into opening-test.mp4, and the phone copy made from it"""
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import opening_pin
    full, phone = parts / 'opening-test.mp4', parts / 'opening-test-phone.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(parts / hook_v), '-c:v', 'copy', str(full)], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(full), *opening_pin.PHONE, str(phone)], check=True)


def picture(name, tone):
    return {'file': f'visuals/backgrounds/{name}.jpg', 'from_words': 'word', 'credit': 'ILLUSTRATION', 'shot': {'framing': 'wide', 'tone': tone, 'kind': 'photo', 'place': 'inside', 'angle': 'ground'},
            'setting': name, 'text': {'type': 'label', 'words': 'word', 'arrives_on': 'word'}}


def page(beats): return '<script>const BEATS=' + json.dumps(beats) + ';</script>'


class Repo:
    def __init__(self, d, tones=('warm', 'warm', 'cool'), last_hook=4.0, body_start=0.0, flash=False, body_first='b_a', sound=False, late=False):
        self.d = d; self.v = d / 'content' / NAME
        for n in ('scripts', 'pipeline', '.claude/skills/capital-unwrapped-brand'): shutil.copytree(ROOT / n, d / n, ignore=shutil.ignore_patterns('__pycache__'))
        for n in ('channel/imagery_targets.json', 'ops/engine.json'): self.w(n, (ROOT / n).read_text())
        self.w('ops/asks.yaml', ''); self.w('evals/gate_log.csv', (ROOT / 'evals/gate_log.csv').read_text().split('\n')[0] + '\n')
        # hook pictures: (name, seconds, push). The body repeats the hook's three faults, so a body finding is always there to stay a FAIL.
        hook = [[('h_a', 2.0, 1.0), ('h_b', 6.5, 1.0)], [('h_c', 4.0, 1.5), ('h_d', last_hook, 1.0)]]
        body = [(body_first, 2.0, 1.0), ('b_b', 6.5, 1.0), ('b_c', 4.0, 1.5), ('b_d', 4.0, 1.0)]
        if flash: hook[1].insert(1, ('h_e', 0.5, 1.0))
        scenes, pages = [], {'hook.html': [], 'page.html': []}
        t = 0.0; seed = 0
        for p, (scene, pg, pics) in enumerate((('h00', 'hook.html', hook[0]), ('h01', 'hook.html', hook[1]), ('b00', 'page.html', body))):
            if pg == 'page.html': end, t = t, body_start
            for i, (name, dur, z) in enumerate(pics):
                seed += 1
                if not (self.v / f'visuals/backgrounds/{name}.jpg').exists(): self.image(f'{name}.jpg', seed)
                pages[pg].append({'id': f'{scene}.{i}', 't0': t, 'dur': dur, 'add': [{'k': 'bgm', 'img': name, 't0': t, 'z': z}]}); t += dur
            scenes.append({'paragraph': p, 'scene': scene, 'headline': 'word', 'source_line': '', 'pictures': [picture(n, tones[p]) for n, _, _ in pics]})
        self.w(f'content/{NAME}/visuals/SCENES.yaml', json.dumps({'scenes': scenes}))
        self.w(f'content/{NAME}/visuals/spec.py', "BUILDER = 'visuals/v5/build_scenes.py'\nHOOK_PARAGRAPHS = 2\nSPEC = []\n")
        self.w(f'content/{NAME}/visuals/v5/build_scenes.py', '# reads visuals/SCENES.yaml\nimport pathlib, sys\nw = pathlib.Path(sys.argv[2]); w.joinpath("page.html").write_text("<script>const BEATS=[];</script>")\n')
        self.w(f'content/{NAME}/visuals/imagery.json', '{"version": "v5"}')
        self.w(f'content/{NAME}/visuals/shots.json', json.dumps({q['file'].rsplit('/', 1)[1][:-4]: dict(q['shot'], setting=q['setting']) for sc in scenes for q in sc['pictures']}))
        self.w(f'content/{NAME}/visuals/hook_page.py', 'import pathlib, sys\nw = pathlib.Path(sys.argv[2]); w.mkdir(parents=True, exist_ok=True)\n'
               'w.joinpath("hook.html").write_text("<script>const BEATS=[];</script> built today"); w.joinpath("hook_meta.json").write_text("{}")\n')
        self.w(f'content/{NAME}/voice/lines.json', json.dumps([{'p': p, 'sec': 'Hook' if p < 2 else 'One', 'text': 'word'} for p in range(3)]))
        self.w(f'content/{NAME}/voice/hook_words.json', '[]')
        self.w(f'content/{NAME}/voice/hook_durs.json', json.dumps({'durs': [end]}))
        self.w(f'content/{NAME}/voice/hook_mix.wav', 'the hook narration')
        self.w(f'content/{NAME}/script.md', '# t\n\n## Hook\n[x] word\n')
        self.w(f'content/{NAME}/status.md', f'# Status\n\n## 4b. Opening\n- [ ] {BOX}\n')
        if late: pages['hook.html'][-1]['add'].append({'k': 'bgm', 'img': 'h_d', 't0': end + 0.1, 'z': 1.7})      # a push of the last hook picture past the hook's end
        for pg, beats in pages.items(): self.w(f'WORK/pictures_t_work/{pg}', page(beats))
        self.w('WORK/pictures_t_work/meta.json', json.dumps({'T0': end})); self.w('WORK/pictures_t_work/hook_meta.json', '{"T0": 0.0}')
        self.w('WORK/pictures_t/frame_fill.txt', f'video: {NAME}\n')
        # the WORK folder that made the film he was sent: hook_v.mp4, its page and key, and the film itself (a smaller copy, as the phone copy is)
        if sound:
            tone(self.v / 'voice/hook_mix.wav', 1.5); tone(self.v / 'voice/body.wav', 20)
            self.w(f'content/{NAME}/voice/sentences.json', '[]')
        parts = d / 'WORK/film'; self.w('WORK/film/hook.html', page(pages['hook.html'])); self.w('WORK/film/hook_meta.json', '{"T0": 0.0}')
        self.w('WORK/film/hook_v.html.last', sha(parts / 'hook.html') + '\nrest')
        film(parts / 'hook_v.mp4'); opening_test(parts)
        self.film_record()
        self.w('pin.py', PIN)

    def w(self, rel, text):
        p = self.d / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)

    def image(self, name, seed):
        f = self.v / 'visuals/backgrounds' / name; f.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(np.random.default_rng(seed).integers(0, 255, (16, 16), np.uint8)).resize((160, 90), Image.NEAREST).convert('RGB').save(f, quality=95)

    def film_record(self, name='2026-12-30', verdict='PASS', film_sha=None, film_file='opening-test-phone.mp4', at='10:00'):
        """what `pre_albert.py --opening` leaves under audits/: the film's sha256 and what it was made from"""
        self.film = film_sha or sha(self.d / 'WORK/film' / film_file)
        self.w(f'content/{NAME}/audits/{name}_pre_albert_opening.md', f'# pre_albert opening: {verdict} ({name} {at} ET)\n\n- video: x.mp4\n- sha256: {self.film}\n'
               + ''.join(f'- input {n}: {sha(self.v / n)}\n' for n in ('voice/hook_durs.json', 'voice/hook_mix.wav')))

    def run(self, *argv):      # its own heavy lock: a real film or assembly on this machine must not turn these tests red
        env = dict(os.environ, YS_HEAVY_LOCK=str(self.d / 'heavy.lock'))
        return subprocess.run([sys.executable, *argv], cwd=self.d, env=env, capture_output=True, text=True, timeout=600)

    def say(self, words='Okay, all good', *extra, source='main chat, about the opening film'):
        r = self.run('scripts/approve.py', 'record', f'content/{NAME}', '--box', 'approved the opening', '--words', words, '--source', source, *extra)
        assert r.returncode == 0, r.stdout + r.stderr
        return r.stdout

    def look(self):
        self.w('probe.py', PROBE)
        r = self.run('probe.py', f'content/{NAME}')
        assert r.returncode == 0, r.stdout + r.stderr
        return json.loads(r.stdout.strip().split('\n')[-1])

    def edit(self, rel, fn): f = self.v / rel; f.write_text(fn(f.read_text()))

    def pin(self, film_sha=None, fails=None, more=()):
        r = self.run('pin.py', 'pin', f'content/{NAME}', '--film', film_sha or self.film, '--from', 'WORK/film', *more)
        if fails is None: assert r.returncode == 0, r.stdout + r.stderr
        else: assert r.returncode == 1 and fails in r.stderr and not (self.v / 'visuals/opening_pin/pin.json').exists(), (r.returncode, r.stdout, r.stderr)
        return r


def has(lines, what): return any(what in x for x in lines)


def strict(r):
    got = r.look()
    assert not got['note'], got['note']
    for x in HOOK: assert has(got['fail'], x), (x, got['fail'])


@pytest.fixture(scope='module')
def base(tmp_path_factory):
    r = Repo(tmp_path_factory.mktemp('opening') / 'repo'); r.say(); r.pin()
    return r


def copy_of(base, tmp_path):
    shutil.copytree(base.d, tmp_path / 'repo')
    r = object.__new__(Repo); r.d = tmp_path / 'repo'; r.v = r.d / 'content' / NAME; r.film = base.film
    return r


@pytest.fixture
def approved(base, tmp_path): return copy_of(base, tmp_path)


def test_the_pinned_opening_gets_a_note_and_the_body_stays_a_fail(approved):
    got = approved.look()
    for x in HOOK: assert has(got['note'], x) and not has(got['fail'], x), (x, got)
    assert all(x.startswith('NOTE ' + MARK) and f'film {approved.film[:12]}' in x for x in got['note'])
    for x in ('b00.0 is replaced after 2.00 s', 'scene picture b00.1', 'MOTION: b00.2 pushes in 1.5 times'): assert has(got['fail'], x), (x, got['fail'])
    assert has(got['note'], CUT) and not has(got['fail'], CUT), got


def test_the_page_he_watched_is_judged_not_the_page_built_today(approved):
    f = approved.d / 'WORK/pictures_t_work/hook.html'; f.write_text(f.read_text().replace('"z": 1.0', '"z": 3.0'))
    approved.w(f'content/{NAME}/visuals/v5/graphics.yaml', 'h00.0: {z: 3.0}\n')
    got = approved.look()
    assert not has(got['fail'] + got['note'], 'pushes in 3') and has(got['note'], ZOOM), got
    assert approved.run('pin.py', 'unpin', f'content/{NAME}').returncode == 0
    got = approved.look()
    assert has(got['fail'], 'h00.0 pushes in 3') and not got['note'], got


def test_a_cut_across_the_join_stays_a_fail(tmp_path):
    r = Repo(tmp_path / 'r', tones=('warm', 'warm', 'warm')); r.say(); r.pin()
    got = r.look()
    assert has(got['fail'], CUT) and not has(got['note'], CUT), got


def test_a_last_hook_picture_held_into_the_body_stays_a_fail(tmp_path):
    r = Repo(tmp_path / 'r', last_hook=2.0, body_start=0.2); r.say(); r.pin()
    assert has(r.look()['fail'], 'h01.1 is replaced after 2.20 s')


def test_a_hook_picture_used_again_in_the_body_stays_a_fail(tmp_path):
    r = Repo(tmp_path / 'r', body_first='h_a'); r.say(); r.pin()
    got = r.look()
    assert has(got['fail'], 'h_a is used 2 times') and not has(got['note'], 'used 2 times'), got


def test_flashing_in_a_pinned_opening_stays_a_fail(tmp_path):
    r = Repo(tmp_path / 'r', flash=True); r.say(); r.pin()
    assert has(r.look()['fail'], 'flashing')


# ---------- when no pin is written ----------
def test_without_a_pin_everything_is_strict_even_with_his_yes(tmp_path):
    r = Repo(tmp_path / 'r'); assert 'opening_pin.py pin' in r.say()
    strict(r)


def test_no_yes_of_his_writes_no_pin(tmp_path):
    r = Repo(tmp_path / 'r'); r.pin(fails='no standing yes')
    strict(r)


def test_a_topic_message_yes_alone_writes_no_pin(tmp_path):
    r = Repo(tmp_path / 'r')
    r.w('go.py', "import sys; sys.path.insert(0,'scripts'); import approve\n"
        f"approve.ledger_add('30 Dec 2026', '{NAME}', {BOX!r}.replace('*',''), 'Yes go ahead', approve.TOPIC_SOURCE + 'chat; opening box', 'yes')\n")
    assert r.run('go.py').returncode == 0
    r.edit('status.md', lambda t: t.replace(f'- [ ] {BOX}', f'- [x] {BOX} **Albert (30 Dec 2026):** "Yes go ahead"'))
    r.pin(fails='topic-message')


def test_another_videos_yes_writes_no_pin(tmp_path):
    r = Repo(tmp_path / 'r'); r.w('content/2026-12-30-another/status.md', f'# Status\n\n## 4b. Opening\n- [ ] {BOX}\n')
    got = r.run('scripts/approve.py', 'record', 'content/2026-12-30-another', '--box', 'approved the opening', '--words', 'Okay, all good', '--source', 'main chat, about the opening film')
    assert got.returncode == 0, got.stdout + got.stderr
    r.pin(fails='no standing yes')


def test_words_typed_on_the_page_or_in_the_ledger_alone_write_no_pin(tmp_path):
    r = Repo(tmp_path / 'r'); r.say()
    led = r.d / 'memory/APPROVALS.md'; kept = led.read_text(); led.unlink(); r.pin(fails='no standing yes')
    led.write_text(kept); r.edit('status.md', lambda t: f'# Status\n\n## 4b. Opening\n- [ ] {BOX}\n'); r.pin(fails='no standing yes')


def test_yes_then_not_yet_then_the_same_yes_again_can_be_pinned(tmp_path):
    r = Repo(tmp_path / 'r'); r.say(); r.say('I will look again', '--not-yet'); r.pin(fails='no standing yes'); r.say('Okay, all good', '--again')
    r.pin(); assert has(r.look()['note'], ZOOM)


@pytest.mark.parametrize('case', ['a film no record names', 'a failed record', 'a film made after his yes', 'one changed word', 'one changed word, the full film too', 'another page', 'other timings', 'another voice', 'another picture in the plan'])
def test_only_the_film_he_was_sent_is_pinned(tmp_path, case):
    r = Repo(tmp_path / 'r'); r.say(); audits = r.v / 'audits'
    if case == 'a film no record names': r.pin('cd' * 32, fails='no PASS record')
    if case == 'a failed record':
        shutil.rmtree(audits); r.film_record(verdict='FAIL'); r.pin(fails='no PASS record')
    if case == 'a film made after his yes':
        shutil.rmtree(audits); r.film_record('2999-01-01'); r.pin(fails='he did not see it')
    if case.startswith('one changed word'):      # filmed again: the film he watched keeps its name, hook_v.mp4 is the new take
        film(r.d / 'WORK/film/hook_v.mp4', word=True); r.pin(fails="not shown to hold hook_v.mp4's frames")
        if case.endswith('too'):      # the new take's own full film beside his old phone copy
            kept = (r.d / 'WORK/film/opening-test-phone.mp4').read_bytes(); opening_test(r.d / 'WORK/film'); (r.d / 'WORK/film/opening-test-phone.mp4').write_bytes(kept)
            r.pin(fails="not shown to hold hook_v.mp4's frames")
    if case == 'another page':
        (r.d / 'WORK/film/hook.html').write_text((r.d / 'WORK/film/hook.html').read_text() + ' '); r.pin(fails='not filmed from this hook.html')
    if case == 'other timings': r.edit('voice/hook_durs.json', lambda t: t + ' '); r.pin(fails='hook_durs.json is not what the film was made from')
    if case == 'another voice': r.edit('voice/hook_mix.wav', lambda t: t + ' again'); r.pin(fails='not what the film was made from')
    if case == 'another picture in the plan': r.edit('visuals/SCENES.yaml', lambda t: t.replace('h_a.jpg', 'h_z.jpg')); r.pin(fails='does not name the hook pictures')


def test_the_full_size_film_can_be_named_too(tmp_path):
    r = Repo(tmp_path / 'r'); r.say(); r.film_record(film_file='opening-test.mp4'); r.pin()


def test_a_phone_copy_without_its_full_size_film_is_refused(tmp_path):
    r = Repo(tmp_path / 'r'); r.say(); (r.d / 'WORK/film/opening-test.mp4').unlink(); r.pin(fails='full-size film')


@pytest.mark.parametrize('source, at, more, fails', [
    ('main chat, 10:35 ET, about the opening film sent 10:10 ET', '10:00', (), None),
    ('main chat, 10:35 ET, about the opening film sent 10:10 ET', '18:00', (), 'not before his yes'),
    ('main chat, about the opening film', '18:00', (), '--answered'),
    ('main chat, about the opening film', '18:00', ('--answered', '10:35'), 'not before his yes'),
    ('main chat, about the opening film', '10:00', ('--answered', '10:35'), None)])
def test_a_film_of_the_day_of_his_yes_must_be_from_before_the_time_of_it(tmp_path, source, at, more, fails):
    r = Repo(tmp_path / 'r'); day = time.strftime('%Y-%m-%d'); r.say(source=source); shutil.rmtree(r.v / 'audits'); r.film_record(day, at=at)
    r.pin(fails=fails, more=more)


def test_a_push_of_a_hook_picture_past_the_end_of_the_hook_stays_a_fail(tmp_path):
    r = Repo(tmp_path / 'r', late=True); r.say(); r.pin()
    got = r.look()
    assert has(got['fail'], 'h01.1 pushes in 1.7') and has(got['note'], ZOOM), got


# ---------- when a pin no longer stands ----------
@pytest.mark.parametrize('what', ['a later yes in other words', 'a later no, then the same words again', 'no record names the film', 'another film in pin.json', 'a later no', 'a later not yet', 'another picture in the plan', 'other timings', 'the pinned page', 'an unreadable pin', 'the hook count'])
def test_a_pin_that_no_longer_stands_is_strict(approved, what):
    if what == 'a later yes in other words': approved.say('Yes, that new one is good', '--again')
    if what == 'a later no, then the same words again': approved.say('I will look again', '--no'); approved.say('Okay, all good', '--again')
    if what == 'no record names the film': shutil.rmtree(approved.v / 'audits')
    if what == 'another film in pin.json': approved.edit('visuals/opening_pin/pin.json', lambda t: t.replace(approved.film, 'cd' * 32))
    if what == 'a later no': approved.say('I will look again', '--no')
    if what == 'a later not yet': approved.say('I will look again', '--not-yet')
    if what == 'another picture in the plan': approved.edit('visuals/SCENES.yaml', lambda t: t.replace('h_a.jpg', 'h_b.jpg'))
    if what == 'other timings': approved.edit('voice/hook_durs.json', lambda t: t.replace('16.5', '15.5'))
    if what == 'the pinned page': approved.edit('visuals/opening_pin/hook.html', lambda t: t + ' ')
    if what == 'an unreadable pin': approved.edit('visuals/opening_pin/pin.json', lambda t: '{')
    if what == 'the hook count': approved.edit('visuals/spec.py', lambda t: t.replace('HOOK_PARAGRAPHS = 2', 'HOOK_PARAGRAPHS = 3'))      # HookCountError is a SystemExit
    got = approved.look()
    assert not got['note'], got['note']
    assert has(got['fail'], 'was NOT measured' if what == 'another picture in the plan' else 'pushes in 1.5'), got['fail']


def test_body_work_does_not_end_the_exception(approved):
    s = json.loads((approved.v / 'visuals/SCENES.yaml').read_text()); s['scenes'][2]['headline'] = 'new body words'
    approved.w(f'content/{NAME}/visuals/SCENES.yaml', json.dumps(s)); approved.image('b_d.jpg', 77)
    assert has(approved.look()['note'], ZOOM)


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


def test_the_pictures_reviewer_reads_the_notes_in_map_md(approved):
    approved.w('map.py', "import pathlib, sys\nsys.path[:0] = ['pipeline/qa', 'scripts']\nimport pictures_pack as p\no = pathlib.Path('out'); o.mkdir()\n"
               "(o / 'map.md').write_text('# map\\n\\na\\nb\\nc\\nd\\n')\n"
               f"p.variety_into_map(pathlib.Path('content/{NAME}').resolve(), o, pathlib.Path('WORK/pictures_t_work').resolve())\n")
    r = approved.run('map.py'); assert r.returncode == 0, r.stderr
    t = (approved.d / 'out/map.md').read_text()
    assert 'NOTE ' + MARK in t and ZOOM in t, t


# ---------- the render ----------
def render(r, opening=True):
    r.w('pipeline/render/engine/shoot.py', SHOOT); r.w('pipeline/qa/opening_check.py', '')
    for f, add in (('pipeline/render/engine/fingerprint.py', 'def require_render_env(): return sys.executable'), ('pipeline/render/engine/voice_sound.py', 'def sound(wav, work, video): return wav'),
                   ('pipeline/qa/voice_check.py', 'def check(*a, **k): return True, []')):
        t = (r.d / f).read_text(); add = f'\nimport sys\n{add}\n'
        cut = t.find("\nif __name__ == '__main__':"); (r.d / f).write_text(t + add if cut < 0 else t[:cut] + add + t[cut:])
    return r.run('pipeline/render/engine/render_video.py', f'content/{NAME}', 'WORK/render', *(['--opening'] if opening else ['--path', 'local']))


def tone(f, seconds): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'sine=duration={seconds}', str(f)], check=True)


@pytest.fixture(scope='module')
def sounding(tmp_path_factory):
    """a pinned video with real sound and a voiced body, so the render's own join runs"""
    r = Repo(tmp_path_factory.mktemp('render') / 'repo', sound=True); r.say(); r.pin()
    return r


def frames(f, n): return subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-map', '0:v', '-frames:v', str(n), '-f', 'framemd5', '-'], capture_output=True, text=True, check=True).stdout.split('\n')


def md5s(f, n=200): return [l.rsplit(',', 1)[1].strip() for l in frames(f, n) if l and not l.startswith('#')]


def test_the_render_joins_the_pinned_hook_to_the_body_and_never_films_the_hook(sounding, tmp_path):
    r = copy_of(sounding, tmp_path)
    got = render(r); w = r.d / 'WORK/render'
    assert got.returncode == 0, got.stdout + got.stderr
    assert (w / 'filmed.log').read_text().split() == ['page.html'] and 'opening pinned' in got.stdout
    pinned = md5s(r.v / 'visuals/opening_pin/hook_v.mp4'); out = md5s(w / 'opening-test.mp4')
    assert len(pinned) == 60 and out[:60] == pinned and len(out) == 105, (len(pinned), len(out))
    assert (w / 'hook.html').read_bytes() == (r.v / 'visuals/opening_pin/hook.html').read_bytes()


def test_without_a_pin_the_render_films_the_hook(sounding, tmp_path):
    r = copy_of(sounding, tmp_path); assert r.run('pin.py', 'unpin', f'content/{NAME}').returncode == 0
    got = render(r)
    assert got.returncode == 0, got.stdout + got.stderr
    assert (r.d / 'WORK/render/filmed.log').read_text().split() == ['hook.html', 'page.html']


@pytest.mark.parametrize('what, said', [('no hook_v', 'opening_pin.py fetch'), ('another hook_v', 'opening_pin.py fetch'), ('another voice', 'not the narration'),
                                        ('other timings', 'would not start where it ends'), ('a later no', 'opening_pin.py unpin')])
def test_the_render_refuses_and_films_nothing(sounding, tmp_path, what, said):
    r = copy_of(sounding, tmp_path); hv = r.v / 'visuals/opening_pin/hook_v.mp4'
    if what == 'no hook_v': hv.unlink()
    if what == 'another hook_v': hv.write_bytes(hv.read_bytes() + b'x')
    if what == 'another voice': tone(r.v / 'voice/hook_mix.wav', 3)
    if what == 'other timings': r.edit('voice/hook_durs.json', lambda t: t.replace('16.5', '15.5'))
    if what == 'a later no': r.say('I will look again', '--no')
    got = render(r)
    assert got.returncode != 0 and 'RENDER:' in got.stderr and said in got.stderr, got.stdout + got.stderr
    assert not (r.d / 'WORK/render/filmed.log').exists() and not (r.d / 'WORK/render/opening-test.mp4').exists()


def test_the_full_render_takes_the_pinned_hook_and_never_films_it(sounding, tmp_path):
    r = copy_of(sounding, tmp_path)
    for f, add in (('pipeline/qa/contract_check.py', "def render_gate(*a, **k): return False, [], ''"), ('pipeline/qa/plan_gate.py', 'def gate(*a, **k): return True, []'),
                   ('pipeline/qa/plan_holds.py', "def from_folder(v): return [], ''"), ('pipeline/render/engine/render_tail.py', 'def finish(*a, **k): return 0\ndef verdict_line(rc): return "done:"'),
                   ('pipeline/qa/voice_check.py', 'def write_record(*a, **k): pass')):
        p = r.d / f; t = p.read_text(); cut = t.find("\nif __name__ == '__main__':"); add = f'\n{add}\n'; p.write_text(t + add if cut < 0 else t[:cut] + add + t[cut:])
    got = render(r, opening=False)
    assert got.returncode == 0, got.stdout + got.stderr
    assert (r.d / 'WORK/render/filmed.log').read_text().split() == ['page.html', 'page.html']      # the two body halves, no hook
    # the fixture's narration is 1.5 s (45 frames) and its approved film 60: the full film takes the approved frames up to the narration's end, no others
    got = md5s(r.d / 'WORK/render/hook_v.mp4'); pinned = md5s(r.v / 'visuals/opening_pin/hook_v.mp4')
    assert 45 <= len(got) <= 48 and got == pinned[:len(got)], (len(got), len(pinned))


def test_a_hook_film_no_longer_than_its_narration_is_not_cut(approved, tmp_path):
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import opening_pin
    hv = approved.v / 'visuals/opening_pin/hook_v.mp4'
    assert opening_pin.cut(hv, 2.01, tmp_path / 'o.mp4') is None and not (tmp_path / 'o.mp4').exists()
    assert opening_pin.cut(hv, 1.0, tmp_path / 'o.mp4') and 30 <= len(opening_pin.frames(tmp_path / 'o.mp4')) <= 33


@pytest.mark.parametrize('what', ['another sound setting'])
def test_the_render_refuses_another_finished_sound(sounding, tmp_path, what):
    r = copy_of(sounding, tmp_path)
    p = r.v / 'visuals/opening_pin/pin.json'; d = json.loads(p.read_text()); d['sound_setting'] = 'raw'; p.write_text(json.dumps(d))
    got = render(r)
    assert got.returncode != 0 and 'finished sound' in got.stderr and not (r.d / 'WORK/render/filmed.log').exists(), got.stdout + got.stderr


def test_fetch_brings_back_the_pinned_film_and_refuses_another(approved):
    hv = approved.v / 'visuals/opening_pin/hook_v.mp4'; want = sha(hv); hv.unlink()
    assert approved.run('pin.py', 'fetch', f'content/{NAME}').returncode == 0 and sha(hv) == want
    hv.unlink(); next((approved.d / 'hub').rglob('*hook_v.mp4')).write_bytes(b'x')
    got = approved.run('pin.py', 'fetch', f'content/{NAME}')
    assert got.returncode == 1 and not hv.exists(), got.stdout + got.stderr


if __name__ == '__main__': sys.exit(pytest.main([__file__, '-q']))
