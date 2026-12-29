"""Two lists of pipeline/qa/ai_tells.py. Run: python3 tests/test_ai_tells_lists.py
i196 (R16, Albert, 19 Dec 2026: every financial number is followed by its summary): a paragraph that ENDS on a money figure is listed, one that goes on is not.
i164: a wording on the known-wrong list is found on screen too (the scene file, or the old picture plan), and the callers that read the list then fail."""
import pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); import precheck
WRONG = 'It cost them nothing'      # a pattern of known_wrong.tsv


def run(script='[n] It was a good year for them.', **visuals):
    with tempfile.TemporaryDirectory() as d:
        v = pathlib.Path(d); (v / 'visuals').mkdir(); (v / 'script.md').write_text('## Hook\n' + script + '\n')
        for name, text in visuals.items(): (v / 'visuals' / name.replace('_', '.')).write_text(text)
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/ai_tells.py'), str(v / 'script.md')], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr
        return r.stdout


def listed(script): return [l for l in run(script).split('MONEY FIGURE', 1)[1].split('\n\n')[0].splitlines()[1:] if l.strip()]


def test_a_paragraph_that_ends_on_a_money_figure_is_listed():
    out = listed('[n] It sold more. Sales came to 215.9 billion dollars.\n[n] It paid $40 billion. That is what a small country earns in a year.\n[n] It has 900 satellites.')
    assert len(out) == 1 and '215.9' in out[0], out


def test_known_wrong_words_on_screen_are_in_the_same_list():
    scene = "scenes:\n- headline: %s\n  spoken: x\n  pictures:\n  - text: {words: '%s'}\n"
    for name, files in (('headline', dict(SCENES_yaml=scene % (WRONG, 'a'))), ('text on a picture', dict(SCENES_yaml=scene % ('a', WRONG))), ('old plan', dict(spec_py=f"SPEC = [{{'t': '{WRONG}'}}]"))):
        out = run(**files); assert 'on screen, ' in out and not precheck.ai_tells_ok(out), (name, out[-300:])
    clean = run(SCENES_yaml=scene % ('a', 'b'), spec_py=f"SPEC = ['{WRONG}']"); assert precheck.ai_tells_ok(clean), 'a scene video is judged by its scene file, not by the plan of another film: ' + clean[-300:]
    broken = run(SCENES_yaml='scenes: [a: b: c'); assert '[UNREAD]' in broken and not precheck.ai_tells_ok(broken), broken[-300:]


if __name__ == '__main__':
    for k, f in sorted(globals().items()):
        if k.startswith('test_'): f(); print('ok', k)
