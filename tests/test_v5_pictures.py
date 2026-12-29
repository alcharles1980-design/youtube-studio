"""shot_kind.py's v5 checks (Albert, 27 Dec 2026: every image and setting different, numbers shown many ways): only for a video whose visuals/imagery.json says v5."""
import contextlib, copy, io, json, pathlib, re, sys, tempfile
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
    assert n([{'k': 'card', 'big': '$19.6 billion'}]) == dict(number=True, number_style=None, white_card=True, unknown_overlays=[])
    assert n([{'k': 'kin', 't': 'about 14'}])['number'] and not n([{'k': 'bgm', 'img': 'p6a'}])['number']
    assert not n([{'k': 'split', 'a': {'img': 'p48', 'label': 'then'}, 'b': {'img': 'p49', 'label': 'now'}}])['number'], 'a picture name with digits is not a number on screen'
    assert n([{'k': 'tag', 'a': 'x', 'number_style': 'C'}]) == dict(number=True, number_style='C', white_card=False, unknown_overlays=[])


def spec_video(extra, bg=None, entry=None, version='v5', hook=0):
    """8 passages written the way SpaceX is (spec.py, v4 entries), each with a styled number; `extra` = {passage: overlay added to its second sentence}. -> (exit code, what was printed, the plan)"""
    S, labs = [], {}
    for p in range(8):
        sts = []
        for j in range(3):
            name = 'pic' + 'abcdefgh'[p] + 'xyz'[j]; labs[name] = dict(framing=FR[(p + j) % 3], place='outside', angle='ground', kind=KI[j], tone='warm' if p % 2 else 'cool', setting=f'place {p}')
            add = [{'k': 'bgm', 'img': name}] if not (bg and p in bg and j == 0) else []
            if j == 0: add.append({'k': 'tag', 'a': '14 rockets', 'number_style': STYLES[p]})
            if j == 1 and p in extra: add.append(extra[p])
            sts.append(add)
        S.append(dict(dict(v4=True, bg='pic' + 'abcdefgh'[p] + 'x', steps=sts), **((entry or {}).get(p) or {})))
    for name, where in (('own44', 'own place'), ('p48', 'place 2'), ('p49', 'place 2'), ('endpic', 'place 0')):
        labs[name] = dict(framing='wide', place='outside', angle='ground', kind='photo', tone='cool', setting=where)
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d) / '2099-01-01-t'; (v / 'visuals').mkdir(parents=True); (v / 'voice').mkdir()
        (v / 'visuals/imagery.json').write_text(json.dumps({'version': version})); (v / 'visuals/shots.json').write_text(json.dumps(labs))
        (v / 'visuals/spec.py').write_text(f'HOOK_PARAGRAPHS = {hook}\nSPEC = ' + repr(S))
        (v / 'voice/sentences.json').write_text(json.dumps([dict(p=p + hook, s=j, t0=10.0 * p + 3 * j, dur=3.0, sec='Chapter 1') for p in range(8) for j in range(3)]))
        out = io.StringIO()
        with contextlib.redirect_stdout(out): code = sk.main([str(v), '--quiet'])
        return code, out.getvalue(), ip.plan(v)


def test_every_overlay_that_prints_a_number_is_seen_through_a_whole_spec_video():
    assert spec_video({})[0] == 0, spec_video({})[1]
    shows = [{'k': 'pie', 'pct': 34.5, 'title': 'Votes'}, {'k': 'blocks', 'items': ['63 billion']}, {'k': 'bars', 'title': 'Sales', 'items': [['2025', '$11.4bn', 11]]},
             {'k': 'map', 'img': 'picbx', 'pins': [{'x': 0.2, 'y': 0.4, 'l': '170 MISSIONS'}]}, {'k': 'chart2', 'kind': 'pie', 'pct': 34, 'a': 'of sales'}, {'k': 'docz', 'title': 'FILING', 'hl': '82 percent'},
             {'k': 'scale', 'l': '14', 'r': 'one'}, {'k': 'ruler', 'label': 'x', 'mid': 5}, {'k': 'wall', 'imgs': [], 't': '10 million'}, {'k': 'note', 't': '35 AGAINST 44', 'big': True},
             {'k': 'float', 'title': 't', 'items': [['a', 1, '$1,767M', 0]]}, {'k': 'timeline', 'title': 't', 'items': [[2006, 'first']]}, {'k': 'chap', 'n': 2, 't': 'money'}]
    for o in shows:
        assert ip.number_of([o])['number'], o
        code, out, _ = spec_video({1: o}); assert code == 1 and 'no number_style' in out, (o, out)


def test_names_places_and_sources_are_not_numbers():
    quiet = [{'k': 'split', 'a': {'img': 'p48', 'big': 'THEN', 'cap': 'before'}, 'b': {'img': 'p49', 'big': 'NOW', 'cap': 'after'}}, {'k': 'stamp', 't': 'WHO PAYS?', 'x': 130, 'y': 760, 'r': -1},
             {'k': 'quote', 'q': 'A FUEL LEAK', 's': 'FAA, 2Q 2006'}, {'k': 'note', 't': 'IMAGE: NASA, 2012', 'big': False}, {'k': 'src', 't': 'SpaceX 424B4, 11 Jun 2026'},
             {'k': 'docz', 'title': 'THE FILING', 'hl': 'exploration', 'src': 'SOURCE: 424B4'}, {'k': 'endcard', 'next': '<div style="inset:-44px"><img src="bg/picax.jpg" style="opacity:.55"></div>'}]
    for o in quiet:
        assert not ip.number_of([o])['number'], o
    for o in quiet[:6]:
        code, out, pl = spec_video({2: o}); assert code == 0, (o, out)
        assert sum(s['number'] for s in pl['steps']) == 8, o


def test_data_carried_forward_is_read():
    last = {}
    ip.number_of([{'k': 'timeline', 'title': 't', 'items': [['2006', 'x']]}], last)
    assert ip.number_of([{'k': 'timeline'}], last)['number']
    ip.number_of([{'k': 'ruler', 'label': 'x', 'mid': '50'}], last)
    assert ip.number_of([{'k': 'rulerv', 'v': 0}], last)['number']


def test_an_overlay_nobody_knows_fails_by_name():
    code, out, _ = spec_video({1: {'k': 'donut', 'big': '34%'}}); assert code == 1 and '"donut"' in out, out


def test_the_list_holds_every_overlay_the_engine_draws():
    page = (ROOT / 'pipeline/render/engine/page_tmpl.html').read_text()
    drawn = set(re.findall(r"\bst\.([a-z0-9]+)\b", page)) | set(re.findall(r"o\.k===?'([a-z0-9]+)'", page))
    drawn -= {'cards', 'stamps', 'chaps', 'tags', 'jars', 'bgms'}      # the engine's own lists of card, stamp, chap, tag, jar and bgm
    assert drawn and drawn <= set(ip.SHOWN), sorted(drawn - set(ip.SHOWN))


def test_every_white_box_is_a_white_card_also_as_a_layout():
    for k in ('card', 'chap', 'split2', 'blocks', 'jar', 'formula'):
        assert ip.number_of([{'k': k}])['white_card'], k
    steps, labs = good()
    assert any('white central card' in f for f in sk.v5_checks(steps, labs, ip.targets(), layouts=[{'p': 3, 'type': 'card'}]))


def test_a_passage_starts_on_its_own_background():
    code, out, pl = spec_video({}, bg={4}, entry={4: {'bg': 'own44'}})
    assert [s['images'] for s in pl['steps'] if s['p'] == 4][0] == ['own44'] and code == 0, out


def test_a_picture_inside_the_end_card_is_shown():
    code, out, pl = spec_video({7: {'k': 'endcard', 'next': '<img src="bg/endpic.jpg">'}})
    assert code == 1 and 'never returns' in out, out


def test_the_hook_is_said_to_be_unchecked():
    assert 'NOT checked' in spec_video({}, hook=4)[1] and 'NOT checked' not in spec_video({})[1]


def test_a_version_that_looks_like_v5_and_is_not_known_says_so():
    for ver in ('v5 draft', 'v5.1.2', 'version 5', '5-final', 'v6b'):
        code, out = run(*good(), imagery={'version': ver})[1], run(*good(), imagery={'version': ver})[0]
        assert code == 1 and 'not a known form' in out[0], (ver, out)
    for ver in ('v4 draft', 'v4.1.2', '', None):
        assert run(*good(), imagery={'version': ver}) == ([], 0), ver
    for ver in ('v5', 'v5.1', 5, ' v6 '):
        assert ip.version_kind(ver) == 'v5', ver


if __name__ == '__main__':
    bad = 0
    for k, f in sorted(globals().items()):
        if k.startswith('test_') and callable(f):
            try: f()
            except BaseException as e:
                bad += 1; print(f'FAIL {k}: {type(e).__name__}: {str(e)[:300]}')
    print(f'{__file__}: {bad} failure(s)' if bad else f'{__file__}: all good'); raise SystemExit(1 if bad else 0)
