"""Each AI picture is compared with its note (pipeline/qa/note_match.py). The model is replaced by vectors. Run: python3 tests/test_picture_note.py"""
import pathlib, sys, tempfile
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import note_match as C

STYLE = 'A richly painted full-bleed scene.'


def video(root, n=24, date='2026-12-23'):
    v = pathlib.Path(root) / f'{date}-t'; (v / 'visuals/backgrounds').mkdir(parents=True)
    for i in range(n): (v / f'visuals/backgrounds/p{i:02d}.jpg').write_bytes(f'picture {i}'.encode())
    (v / 'visuals/image_notes.yaml').write_text('images:\n' + ''.join(f"  p{i:02d}: {{note: '{STYLE} Thing number {i}.'}}\n" for i in range(n)))
    C.CACHE = pathlib.Path(root) / 'cache'
    return v


def embedders(wrong):
    """picture i looks like note i; a picture named in `wrong` looks like everything except its own note."""
    def images(paths):
        out = []
        for p in paths:
            i = int(p.stem[1:]); x = np.zeros(24)
            x[:] = 1 if i in wrong else 0
            x[i] = -1 if i in wrong else 1
            out.append(x)
        return np.stack(out)
    texts = lambda ss: np.stack([np.eye(24)[int(s.split()[-1].strip('.'))] for s in ss])
    return images, texts


def test_a_picture_unlike_its_note_fails_and_is_listed(tmp):
    v = video(tmp); C.score(v, embedders({3}))
    res = C.check(v); assert [s for s, _ in res] == ['FAIL'] and 'p03' in res[0][1] and '1 pictures' in res[0][1], res
    ok = v / 'visuals/picture_checks_ok.yaml'; ok.write_text('note_match:\n  p03: {reason: the director looked and it is as meant}\n')
    assert [s for s, _ in C.check(v)] == ['PASS'], C.check(v)

def test_all_fitting_passes_and_the_shared_style_sentence_is_cut(tmp):
    v = video(tmp); C.score(v, embedders(set()))
    assert [s for s, _ in C.check(v)] == ['PASS'], C.check(v)
    assert C.key(v)[2]['p05'] == 'Thing number 5.', C.key(v)[2]['p05']

def test_never_compared_or_changed_since_is_not_a_pass(tmp):
    v = video(tmp)
    assert [s for s, _ in C.check(v)] == ['FAIL']
    C.score(v, embedders(set())); (v / 'visuals/backgrounds/p00.jpg').write_bytes(b'redrawn')
    assert 'not compared' in C.check(v)[0][1], C.check(v)

def test_older_video_only_warns(tmp):
    v = video(tmp, date='2026-12-22'); C.score(v, embedders({3}))
    assert [s for s, _ in C.check(v)] == ['WARN'], C.check(v)

def test_too_few_notes_go_to_the_art_director(tmp):
    v = video(tmp, n=5); C.score(v, embedders(set()))
    res = C.check(v); assert [s for s, _ in res] == ['WARN'] and 'art-director' in res[0][1], res


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try:
                with tempfile.TemporaryDirectory() as d: f(d)
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'note_match test: all good'); sys.exit(1 if fails else 0)
