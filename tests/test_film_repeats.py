"""One setting used twice ANYWHERE in the film is named as advice, never a FAIL (29 Dec 2026, docs/PICTURE_FIT.md); the 30 s rule is as it was. Vectors injected, no model.
pipeline/qa/scene_similarity.py. Run: python3 tests/test_film_repeats.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import imagery_plan as ip, scene_similarity as ss


def pics(*times): return [dict(name=n, t0=t, order=i) for i, (n, t) in enumerate(times)]
EMB = dict(a=[1, 0, 0], b=[0.83, 0.5578, 0], c=[0, 0, 1], d=[0.78, -0.6258, 0])      # cos(a,b) 0.83, cos(a,d) 0.78


def advice(warns): return [w for w in warns if 'advice' in w]


def test_far_apart_in_time_is_advice_only():
    fails, warns, info = ss.analyse(pics(('a', 0), ('c', 100), ('b', 400), ('d', 700), ('a', 900)), EMB)
    assert '1 pair(s) anywhere look alike (advice)' in info, info      # the info line is what the pack's map.md header shows
    assert not [f for f in fails if 'same scene' in f], fails
    assert len(advice(warns)) == 1 and '1 pair(s)' in advice(warns)[0] and 'a + b 0.83' in advice(warns)[0], warns


def test_nothing_alike_says_nothing_and_a_fail_is_not_said_twice():
    assert not advice(ss.analyse(pics(('a', 0), ('c', 100), ('d', 400)), EMB)[1])
    near = dict(a=[1, 0], b=[0.99, 0.14])
    fails, warns, _ = ss.analyse(pics(('a', 0), ('b', 5)), near)
    assert [f for f in fails if 'same scene' in f] and not advice(warns), (fails, warns)


def test_the_number_is_in_the_targets_file():
    assert ip.targets()['r19']['scene']['film_advise_cosine'] == 0.8


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_') and callable(f): f(); print('ok', n)
