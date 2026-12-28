"""shot_kind.py's v5 checks (Albert, 27 Dec 2026: every image and setting different, numbers shown many ways): only for a video whose visuals/imagery.json says v5."""
import copy, json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import shot_kind as sk, imagery_plan as ip

STYLES = 'TCBPUMTC'
FR, KI = ['wide', 'medium', 'close'], ['photo', 'map', 'document']


def good():
    """8 passages, 3 pictures and one number step each, every passage its own setting"""
    steps, labs = [], {}
    for p in range(8):
        for j in range(3):
            n = f'i{p}_{j}'
            labs[n] = dict(framing=FR[(p + j) % 3], place='outside', angle='ground', kind=KI[j], tone='warm' if p % 2 else 'cool', setting=f'place {p}')
            steps.append(dict(p=p, j=j, t0=10.0 * p + j, dur=1.0, chapter='Chapter 1', images=[n], number=j == 0, **({'number_style': STYLES[p]} if j == 0 else {})))
    return steps, labs


def run(steps, labs, imagery={'version': 'v5'}, name='2099-01-01-t'):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d) / name; (v / 'visuals').mkdir(parents=True)
        (v / 'visuals/imagery_plan.json').write_text(json.dumps({'steps': steps, 'shots': labs}))
        if imagery is not None: (v / 'visuals/imagery.json').write_text(imagery if isinstance(imagery, str) else json.dumps(imagery))
        return [f for f in sk.run(v)[0] if f.startswith('v5')], sk.main([str(v), '--quiet'])


def fails(change):
    steps, labs = good(); change(steps, labs); return ' | '.join(run(steps, labs)[0])


def test_a_good_plan_passes():
    assert run(*good()) == ([], 0)


def test_only_a_v5_video_is_asked():
    steps, labs = good()
    for s in steps: s.pop('number'); s.pop('number_style', None)
    for l in labs.values(): l.pop('setting')
    for im in (None, {}, {'version': 'v4'}, {'version': 4}): assert run(steps, labs, im) == ([], 0), im
    assert run(steps, labs)[1] == 1


def test_a_setting_belongs_to_one_passage():
    assert 'never returns' in fails(lambda s, l: l['i6_1'].update(setting='Place-1'))
    assert 'no "setting" label' in fails(lambda s, l: l['i3_1'].pop('setting'))
    assert 'no "setting" label' in fails(lambda s, l: l['i3_1'].update(setting='  '))


def test_neighbours_differ_in_framing_or_light_at_the_cut():
    def same(s, l): l['i3_0'].update(framing=l['i2_2']['framing'], tone=l['i2_2']['tone'])
    assert 'P%d to P%d' % (2, 3) in fails(same)
    def light_only(s, l): l['i3_0'].update(framing=l['i2_2']['framing'])
    assert fails(light_only) == ''


def test_number_steps():
    assert 'no number_style' in fails(lambda s, l: s[3].pop('number_style'))
    assert 'no number_style' in fails(lambda s, l: s[3].update(number_style='card'))
    assert 'neighbouring number steps' in fails(lambda s, l: s[3].update(number_style='T'))
    assert 'at least 6' in fails(lambda s, l: [s[k].update(number_style='TC'[(k // 3) % 2]) for k in range(0, 24, 3)])
    assert 'do not say' in fails(lambda s, l: s[4].pop('number'))
    assert 'white central card' in fails(lambda s, l: s[4].update(white_card=True))
    assert 'white central card' in fails(lambda s, l: s[4].update(layout='card'))


def test_at_most_two_office_passages():
    def offices(n): return lambda s, l: [l[f'i{p}_{j}'].update(setting=f'{w} {p}') for p, w in zip(range(n), ('glass office', 'board room', 'law offices')) for j in range(3)]
    assert fails(offices(2)) == ''
    assert '3 office or boardroom passages' in fails(offices(3))


def test_nothing_passes_on_no_measurement():
    assert 'no picture' in ' '.join(run([], {})[0])
    assert 'no picture' in fails(lambda s, l: [x.update(images=[]) for x in s if x['p'] == 2])
    assert 'names no paragraph' in fails(lambda s, l: s[0].pop('p'))
    assert 'could not run' in fails(lambda s, l: s[0].update(images=7))
    assert 'could not run' in fails(lambda s, l: s[0].update(t0='soon'))
    for broken in ('{', '[]'):
        for name in ('2099-01-01-t', '2026-12-17-spacex-filings-story'):
            out, code = run(*good(), imagery=broken, name=name); assert code == 1 and 'cannot be read' in out[0], (broken, name, out)
        with tempfile.TemporaryDirectory() as d:      # contract_check and the gates ask r19_video: a broken file never turns SpaceX's checks into advice
            v = pathlib.Path(d) / '2026-12-17-spacex-filings-story'; (v / 'visuals').mkdir(parents=True); (v / 'visuals/imagery.json').write_text(broken)
            assert ip.r19_video(v)


def test_a_spec_video_tells_its_numbers_by_the_overlays():
    n = ip.number_of
    assert n([{'k': 'card', 'big': '$19.6 billion'}]) == dict(number=True, number_style=None, white_card=True)
    assert n([{'k': 'kin', 'words': ['about', '14']}])['number'] and not n([{'k': 'bgm', 'img': 'p6a'}])['number']
    assert not n([{'k': 'split', 'a': {'img': 'p48', 'label': 'then'}, 'b': {'img': 'p49', 'label': 'now'}}])['number'], 'a picture name with digits is not a number on screen'
    assert n([{'k': 'tag', 't': 'x', 'number_style': 'C'}]) == dict(number=True, number_style='C', white_card=False)


if __name__ == '__main__':
    bad = 0
    for k, f in sorted(globals().items()):
        if k.startswith('test_') and callable(f):
            try: f()
            except BaseException as e:
                bad += 1; print(f'FAIL {k}: {type(e).__name__}: {str(e)[:300]}')
    print(f'{__file__}: {bad} failure(s)' if bad else f'{__file__}: all good'); raise SystemExit(1 if bad else 0)
