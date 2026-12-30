"""Versions of the hard pictures (29 Dec 2026): the first order holds three seeds of each hard picture and one of the rest, split over jobs under the run limit; the candidates never
land in visuals/backgrounds; only a confirmed pick does; a re-run orders nothing twice. FAKE HUB ONLY (tests/test_paid_jobs.py): nothing is launched.
pipeline/imagery/gpu_images.py, pipeline/imagery/picks.py, pipeline/qa/scene_check.py. Run: python3 tests/test_picture_versions.py"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
for d in ('tests', 'scripts', 'pipeline', 'pipeline/qa', 'pipeline/imagery', 'pipeline/render/engine'): sys.path.insert(0, str(ROOT / d))
import test_paid_jobs as P
import gpu_images as g, picks, scene_check

NOTES = ('images:\n  h1: {p: 1, note: "two technicians walking between racks"}\n  e1: {p: 1, note: "a barge at sea, no people"}\n'
         '  o1: {p: 2, note: "a quiet harbour", hard: true, hard_why: "tiny figures on the quay go wrong"}\n  o2: {p: 2, note: "a hand on a lever", hard: false, hard_why: "drawn silhouette only, it has not failed"}\n')


def repo(notes=NOTES):
    R = P.Repo(); (R.v / 'visuals/image_notes.yaml').write_text(notes); return R


def specs(R): return [s for k, v in sorted(R.uploads().items()) if k.endswith('.json') and '/in/' in k for s in json.loads(v)['images']]


def order(R, *a): return R.run('pipeline/imagery/gpu_images.py', 'run', R.v, '--wait', '0', *a, *([] if '--versions' in a else ['--versions', '3']))


def test_the_rule_and_the_override_with_a_reason():
    assert g.hard_of('a', dict(note='rows of hands at a bench'))[0] and g.hard_of('a', dict(note='a robot arm'))[0] and g.hard_of('a', dict(note='x', people=True))[0]
    assert not g.hard_of('a', dict(note='an empty hall, no people, no machines'))[0]
    assert not g.hard_of('a', dict(note='a hand', hard=False, hard_why='a drawn glove, never wrong'))[0]
    for bad in (dict(note='x', hard=True), dict(note='x', hard=True, hard_why='no'), dict(note='x', hard='yes', hard_why='because of hands there')):
        try: g.hard_of('a', bad); raise AssertionError(f'no refusal: {bad}')
        except SystemExit as e: assert 'hard_why' in str(e)


def test_plan_says_count_jobs_and_cost_and_launches_nothing():
    R = repo(); rc, out = R.run('pipeline/imagery/gpu_images.py', 'plan', R.v, '--versions', '3')
    assert rc == 0 and '4 pictures (2 hard, 3 versions each): 8 images to make, 1 job(s)' in out and 'expected about $' in out and 'hard: h1' in out and 'hard: o1' in out and 'hard: o2' not in out, out
    assert not R.jobs() and not R.uploads()


def test_one_command_orders_the_versions_with_their_own_seeds_once():
    R = repo(); rc, out = order(R)
    assert rc == 0, out
    sent = specs(R); ids = sorted(s['id'] for s in sent)
    assert ids == ['e1', 'h1__v1', 'h1__v2', 'h1__v3', 'o1__v1', 'o1__v2', 'o1__v3', 'o2'], ids
    assert len({s['seed'] for s in sent}) == 8 and len({s['prompt'] for s in sent if s['id'].startswith('h1')}) == 1
    v = R.v / 'visuals'
    assert sorted(f.stem for f in (v / 'versions').glob('*.jpg')) == ['h1__v1', 'h1__v2', 'h1__v3', 'o1__v1', 'o1__v2', 'o1__v3']
    assert sorted(f.stem for f in (v / 'backgrounds').glob('*.jpg')) == ['e1', 'o2'], 'a candidate reached the folder the film reads'
    assert 'picks.py sheet' in out
    n = len(R.jobs()); rc, out = order(R); assert len(R.jobs()) == n and 'nothing to make' in out, out


def test_a_running_order_is_adopted_not_sent_again():
    R = repo(); R.stage('RUNNING'); order(R); n = len(R.jobs()); rc, out = order(R)
    assert len(R.jobs()) == n == 1 and 'adopted' in out, out
    P.forget(R); rc, out = order(R); assert len(R.jobs()) == 1, f'a lost record sent the versions again: {out}'


def test_candidates_or_an_open_run_never_lead_to_a_second_order():
    R = repo(); order(R); n = len(R.jobs())
    rc, out = order(R, '--versions', '1'); assert len(R.jobs()) == n, f'--versions 1 ordered a picture whose candidates wait for a pick: {out}'
    (R.v / 'visuals/image_notes.yaml').write_text(NOTES.replace('two technicians walking between racks', 'an empty aisle between racks'))
    rc, out = order(R); assert len(R.jobs()) == n, f'a note no longer hard was ordered beside its candidates: {out}'
    R = repo(); R.stage('RUNNING'); order(R)
    (R.v / 'visuals/image_notes.yaml').write_text(NOTES.replace('two technicians walking between racks', 'an empty aisle between racks'))
    rc, out = order(R); assert len(R.jobs()) == 1, f'the versions are out and the plain picture was sent too: {out}'


def test_a_large_order_is_split_under_the_run_limit():
    notes = 'images:\n' + ''.join(f'  h{i}: {{p: 1, note: "a worker {i}"}}\n' for i in range(100)) + ''.join(f'  e{i}: {{p: 1, note: "a hill {i}"}}\n' for i in range(100))
    R = repo(notes); R.stage('RUNNING'); rc, out = order(R)
    assert rc == 3 and len(R.jobs()) >= 3 and len(specs(R)) == 400, out[-800:]
    import _hfjob as hj
    jobs, timeout = g.split(400, 'a100-large', 3)
    assert jobs == len(R.jobs()) and hj.worst_cost('a100-large', timeout) * jobs <= 3 and timeout >= 60 * g.minutes(400 / jobs) * 1.4
    R = repo('images:\n' + ''.join(f'  h{i}: {{p: 1, note: "a worker {i}"}}\n' for i in range(220))); rc, out = order(R)
    assert rc == 1 and 'REFUSED' in out and '--versions 2' in out and not R.jobs() and not R.uploads(), out[-500:]


def jpg(path, colour):
    from PIL import Image
    path.parent.mkdir(parents=True, exist_ok=True); Image.new('RGB', (320, 180), colour).save(path)


def test_only_the_confirmed_pick_reaches_the_film_and_it_is_never_ordered_again():
    R = repo(); v = R.v / 'visuals'
    for n, c in enumerate(('red', 'green', 'blue'), 1):
        jpg(v / f'versions/h1__v{n}.jpg', c); (v / 'versions/depth').mkdir(exist_ok=True); (v / f'versions/depth/h1__v{n}.png').write_bytes(b'd%d' % n)
    assert set(picks.left(R.v)) == {'h1'}
    sheets = picks.sheet(R.v, R.d / 'sheets'); assert len(sheets) == 1 and sheets[0].is_file()
    for bad in ({'h1': 4}, {'h1': 2, 'zz': 1}):
        try: picks.confirm(R.v, bad); raise AssertionError('no refusal')
        except SystemExit as e: assert 'REFUSED' in str(e)
    assert not (v / 'backgrounds/h1.jpg').exists() and not (v / 'picks.yaml').exists(), 'a refused confirm moved a file'
    picks.confirm(R.v, {'h1': 2})
    assert (v / 'backgrounds/h1.jpg').read_bytes() == (v / 'versions/h1__v2.jpg').read_bytes() and (v / 'depth/h1.png').read_bytes() == b'd2'
    assert g.picks(R.v)['h1']['version'] == 2 and not picks.left(R.v)
    picks.confirm(R.v, {'h1': 3}); assert (v / 'backgrounds/h1.jpg').read_bytes() == (v / 'versions/h1__v3.jpg').read_bytes()
    # picked: not ordered again, even on a machine where the picture files are not there
    (v / 'backgrounds/h1.jpg').unlink()
    for f in (v / 'versions').glob('*.jpg'): f.unlink()
    assert not [x for x in g.todo(R.v, (0, 99)) if x['id'].startswith('h1')]


def test_a_scene_that_names_a_candidate_fails():
    R = repo(); jpg(R.v / 'visuals/versions/h1__v1.jpg', 'red')
    pic = dict(file='visuals/versions/h1__v1.jpg', seconds=2.0, credit='ILLUSTRATION', text=dict(words='x', arrives_on='a'))
    fails = scene_check.check_plan([dict(scene='p1', headline='h', t0=0, dur=2.0, spoken='a b', pictures=[pic])], R.v)
    assert any('not picked' in f for f in fails), fails


def test_one_version_is_the_default():
    R = repo(); rc, out = R.run('pipeline/imagery/gpu_images.py', 'run', R.v, '--wait', '0')
    assert rc == 0 and '4 pictures (0 hard, one version each): 4 images to make' in out and sorted(s['id'] for s in specs(R)) == ['e1', 'h1', 'o1', 'o2'], out
    assert not list((R.v / 'visuals').glob('versions/*.jpg'))


def test_the_picture_itself_says_what_is_bought_whatever_the_option():      # pictures review 1, P3
    for first, then in (('3', '1'), ('1', '3'), ('2', '3')):
        for stage in ('RUNNING', 'COMPLETED'):
            R = repo(); R.stage(stage); order(R, '--versions', first); assert len(R.jobs()) == 1
            P.forget(R)
            for f in (R.v / 'visuals').glob('*/*.jpg'): f.unlink()
            rc, out = order(R, '--versions', then)
            sent = [(s['prompt'], s['seed']) for s in specs(R)]      # every request of every job: only a version never asked for may be new
            assert len(sent) == len(set(sent)), f'--versions {first} then {then}, job {stage}: the same picture was sent twice\n{out}'
            assert len(R.jobs()) == 1 or int(then) > int(first), out


def test_any_waiting_version_stops_the_plain_picture_after_any_order_of_options():      # pictures review 2, Q1
    import itertools
    R = repo(); d = R.v / 'visuals/versions'; d.mkdir(exist_ok=True)
    for have in (c for n in (1, 2, 3) for c in itertools.combinations((1, 2, 3), n)):      # every state a sample or a cut-off order can leave, then every option
        for f in d.glob('*.jpg'): f.unlink()
        for i in ('h1', 'e1', 'o1', 'o2'):
            for k in have: (d / f'{i}__v{k}.jpg').write_bytes(b'x')
        for versions in (1, 2, 3):
            ids = [x['id'] for x in g.todo(R.v, (0, 99), versions=versions)]
            assert not [x for x in ids if '__v' not in x], f'versions {have} wait, --versions {versions} orders the plain picture too: {ids}'
            assert not [x for x in ids if (d / f'{x}.jpg').exists()], (have, versions, ids)
    many = 'images:\n' + ''.join(f'  h{n}: {{p: 1, note: "two technicians at bench {n}"}}\n' for n in range(6))
    for first in (('--versions', '3', '--sample', '4'), ('--versions', '2', '--sample', '5')):      # the real command: the sample strides over the versions
        for then in (('--versions', '1'), ('--versions', '1', '--sample', '3')):
            R = repo(many); order(R, *first); got = {s['id'].split('__')[0] for s in specs(R)}; assert got
            rc, out = order(R, *then); sent = [s['id'] for s in specs(R)]
            assert rc == 0 and not [i for i in sent if '__v' not in i and i in got], f'{first} then {then}: {sent}'


def test_plan_advice_names_pictures_no_scene_places_and_asks_for_a_first_look():
    many = 'images:\n' + ''.join(f'  b{n:02d}: {{p: 1, note: "a calm sea number {n}"}}\n' for n in range(30))
    R = repo(many); plan = lambda: R.run('pipeline/imagery/gpu_images.py', 'plan', R.v)
    rc, out = plan(); assert rc == 0 and 'no visuals/SCENES.yaml yet' in out and 'none of these 30' in out and '--sample 16' in out, out
    (R.v / 'visuals/SCENES.yaml').write_text(''.join(f'- file: visuals/backgrounds/b{n:02d}.jpg\n' for n in range(29)))
    rc, out = plan(); assert rc == 0 and '1 of 30 pictures are in no scene' in out and '(b29)' in out, out
    rc, out = order(R, '--versions', '1', '--sample', '16'); sent = [s['id'] for s in specs(R)]
    assert rc == 0 and len(sent) == 15 and sent[0] == 'b00' and 'b28' in sent, (out, sent)       # spread over the plan, not the first 16
    rc, out = plan(); assert 'ADVICE first order' not in out and '15 images to make' in out, out      # looked at: the rest is what is left
    R = repo(many); rc, out = order(R, '--sample', '0'); assert rc == 1 and 'REFUSED' in out and not R.jobs(), out


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f(); print('ok', n)
