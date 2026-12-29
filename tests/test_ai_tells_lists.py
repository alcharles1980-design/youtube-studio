"""Two lists of pipeline/qa/ai_tells.py. Run: python3 tests/test_ai_tells_lists.py
i196 (R16, Albert, 19 Dec 2026: every financial number is followed by its summary): a paragraph that ENDS on a money figure is listed, one that goes on is not.
i164: a wording on the known-wrong list is found on screen too (the scene file, or the old picture plan), and the callers that read the list then fail."""
import json, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); import precheck
WRONG = 'It cost them nothing'      # a pattern of known_wrong.tsv


def run(script='[n] It was a good year for them.', **visuals):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d); (v / 'visuals').mkdir(); (v / 'script.md').write_text('## Hook\n' + script + '\n')
        (v / 'visuals/v5').mkdir()
        for name, text in visuals.items(): (v / 'visuals' / dict(graphics='v5/graphics.yaml').get(name, name.replace('_', '.'))).write_text(text)
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/ai_tells.py'), str(v / 'script.md')], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr
        return r.stdout


def listed(script): return [l for l in run(script).split('MONEY FIGURE', 1)[1].split('\n\n')[0].splitlines()[1:] if l.strip()]


def test_a_paragraph_that_ends_on_a_money_figure_is_listed():
    out = listed('[n] It sold more. Sales came to 215.9 billion dollars.\n[n] It paid $40 billion. That is what a small country earns in a year.\n[n] It has 900 satellites.')
    assert len(out) == 1 and '215.9' in out[0], out


def test_a_changed_period_and_a_repeated_figure_are_listed():      # INBOX i082, i193, i202
    out = run('[n] In nine months it lost 4 billion dollars. In the third quarter it made 431 million dollars.\n[n] That 431 million dollars is new.\n\n## Chapter 2\n[n] In the quarter it sold 431 million dollars of chips.')
    part = lambda head: [l for l in out.split(head, 1)[1].split('\n\n')[0].splitlines()[1:] if l.strip()]
    assert len(part('PERIOD SWITCH')) == 1 and 'nine months -> a quarter' in part('PERIOD SWITCH')[0], part('PERIOD SWITCH')
    assert len(part('SAME FIGURE AGAIN')) == 1 and '431 million' in part('SAME FIGURE AGAIN')[0], part('SAME FIGURE AGAIN')


def test_only_the_spoken_words_are_counted():      # INBOX i014: a header note and the Sources list bent the rhythm numbers
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / 'script.md'; said = '## Hook\n[n] It was a good year for them. Then it was not.\n'; first = []
        for t in (said, '# Title\n[draft 5] A long header note that nobody says aloud, at all. Ultimately.\n\n' + said + '\n## Sources\n[c1] A source line. Ultimately.\n\n## Changes\n[r1] Old words here.\n'):
            f.write_text(t); first.append(subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/ai_tells.py'), str(f)], capture_output=True, text=True, timeout=120).stdout.split('TRIPLETS')[0])
        assert first[0].startswith('sentences 2,') and first[0] == first[1], first


def test_known_wrong_words_on_screen_are_in_the_same_list():
    scene = "scenes:\n- headline: %s\n  spoken: x\n  pictures:\n  - text: {words: '%s'}\n"
    for name, files in (('headline', dict(SCENES_yaml=scene % (WRONG, 'a'))), ('text on a picture', dict(SCENES_yaml=scene % ('a', WRONG))), ('old plan', dict(spec_py=f"SPEC = [{{'t': '{WRONG}'}}]"))):
        out = run(**files); assert 'on screen, ' in out and not precheck.ai_tells_ok(out), (name, out[-300:])
    clean = run(SCENES_yaml=scene % ('a', 'b'), spec_py=f"SPEC = ['{WRONG}']"); assert precheck.ai_tells_ok(clean), 'a scene video is judged by its scene file, not by the plan of another film: ' + clean[-300:]
    broken = run(SCENES_yaml='scenes: [a: b: c'); assert '[UNREAD]' in broken and not precheck.ai_tells_ok(broken), broken[-300:]


def test_every_kind_of_text_a_scene_film_draws_is_read():
    """lessons_review L2: only headline, words, source line and credit were read. The fields are the ones of the SpaceX v5 plan and its builder (build_scenes.py); the last two are keys nobody uses yet."""
    pic = lambda **g: json.dumps({'scenes': [{'scene': 's1', 'headline': 'a', 'spoken': 'a', 'pictures': [dict({'file': 'a.jpg', 'layout': 'chart', 'text': {'words': 'a'}}, **g)]}]})
    graph = lambda **g: dict(SCENES_yaml=pic(graphic=g))
    side = lambda d: dict(SCENES_yaml=pic(), graphics=json.dumps(d))
    drawn = {
        'credit': dict(SCENES_yaml=pic(credit=WRONG)), 'source line': dict(SCENES_yaml=json.dumps({'scenes': [{'headline': 'a', 'source_line': WRONG}]})),
        'chart title': graph(title=WRONG), 'bar label': graph(bars=[dict(label=WRONG, value=1)]), 'shown value': graph(bars=[dict(label='a', shown=WRONG)]),
        'card, big': graph(terms=[dict(big=WRONG)]), 'card, small': graph(terms=[dict(big='a', small=WRONG)]), 'ring label': graph(rings=[dict(label=WRONG, share=.5)]),
        'document line': graph(lines=[dict(text=WRONG)]), 'document, one sentence on two lines': graph(lines=[dict(text='It cost them'), dict(text='nothing')]),
        'list text': graph(list=[dict(n=1, text=WRONG)]), 'timeline, when': graph(points=[dict(when=WRONG)]), 'timeline, what': graph(points=[dict(when='a', what=WRONG)]),
        'map name': graph(places=[dict(name=WRONG, lat=1)]), 'map note': graph(places=[dict(name='a', note=WRONG)]), 'payer name': graph(payers=[dict(name=WRONG)]),
        'payer, when': graph(payers=[dict(name='a', when=WRONG)]), 'document heading (note)': graph(note=WRONG), 'marked up': graph(title='It <b>cost</b> them&#32;nothing'),
        'panel title': side({'p1.0': dict(mode='bars', title=WRONG)}), 'panel item': side({'p1.0': dict(mode='bars', items=[['a', 1, WRONG, 'cyan']])}),
        'panel, big': side({'p1.0': dict(mode='share', big=WRONG)}), 'panel, sub': side({'p1.0': dict(mode='share', sub=WRONG)}),
        'screen in a picture': side({'screens': {'pic': [dict(kind='plate', t=WRONG)]}}), 'screen, second line': side({'screens': {'pic': [dict(t='a', s=WRONG)]}}),
        'split bar label': side({'split': {'Some': dict(total='a', total_label=WRONG)}}), 'payer caption': side({'payer_pictures': {'NASA': ['a.jpg', WRONG]}}),
        'a new key': graph(footnote=WRONG), 'a new list': graph(callouts=[[WRONG]])}
    missed = [k for k, files in drawn.items() if precheck.ai_tells_ok(run(**files))]; assert not missed, f'drawn and not read: {missed}'
    unseen = {'spoken cue': graph(bars=[dict(label='a', on=WRONG)]), 'map view': graph(view=WRONG), 'link to the next scene': dict(SCENES_yaml=json.dumps({'scenes': [{'headline': 'a', 'link_to_next': WRONG}]})),
              'placing': side({'layout': {'pic': dict(text=WRONG)}})}
    wrong = [k for k, files in unseen.items() if not precheck.ai_tells_ok(run(**files))]; assert not wrong, f'never on screen and flagged: {wrong}'


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
