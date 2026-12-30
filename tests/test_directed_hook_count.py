"""pipeline/voice/directed.py cuts the narration into hook and body at the video's OWN hook (spec.py HOOK_PARAGRAPHS, the Hook rows), not at
paragraph 4, the SpaceX film's count (found 30 Dec 2026 on the Anthropic film, whose hook is 6 paragraphs)."""
import argparse, json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/voice')]
import directed as X


def main():
    with tempfile.TemporaryDirectory() as d:
        video = pathlib.Path(d) / 'video'; v = video / 'voice'; v.mkdir(parents=True); (video / 'visuals').mkdir()
        (video / 'visuals/spec.py').write_text('HOOK_PARAGRAPHS = 6\n')
        lines = [dict(p=p, s=0, sec='Hook' if p < 6 else 'Chapter 1: X', vis='', text=f'Line {p}.', say=f'Line {p}.') for p in range(8)]
        (v / 'lines.json').write_text(json.dumps(lines))
        (v / 'v5_settings.json').write_text(json.dumps({'categories': {}, 'paragraphs': {}}))
        (v / 'v5_direction.json').write_text(json.dumps({'paragraphs': [dict(p=r['p'], sentences=[dict(text=r['text'])]) for r in lines]}))
        rows = [dict(r, t0=float(r['p']), dur=1.0) for r in lines]
        X.join_raw = lambda *a, **k: ([0] * 80, 10, [dict(r) for r in rows])
        X.one_gain = lambda raw, sr, wav, gain=None: (0.0, 0.0)
        out = pathlib.Path(d) / 'out'; out.mkdir()
        hook, body = X.assemble_raw(argparse.Namespace(), v, X.Direction(v), [], [], out)
    assert [r['p'] for r in hook] == list(range(6)), f'hook paragraphs {[r["p"] for r in hook]}'
    assert [r['p'] for r in body] == [6, 7] and body[0]['t0'] == 0.0, f'body {body}'
    print('directed hook count: all good')


if __name__ == '__main__': main()
