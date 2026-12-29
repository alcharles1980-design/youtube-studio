"""pipeline/voice/directed.py: voicing only the NEW passages of a finished narration and joining them with the old takes (28 Dec 2026, the
story passages of v6). A new paragraph renumbers every passage after it, so a take is found by its WORDS, never by its old number."""
import json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'pipeline/voice')]
import directed as X


def refused(argv):
    try: X.main(argv)
    except SystemExit as e: return str(e)
    return ''


def setup(d):
    v = d / 'video/voice'; v.mkdir(parents=True)
    lines = [dict(p=p, s=0, sec='S', vis='', text=t, say=t) for p, t in enumerate(['Old first line.', 'A brand new story line.', 'Old second line.'])]
    (v / 'lines.json').write_text(json.dumps(lines))
    (v / 'v5_settings.json').write_text(json.dumps({'categories': {'warm': {'A': [.6, .36], 'B': [.8, .3], 'level': 0}}, 'paragraphs': {'0': 'warm', '1': 'warm', '2': 'warm'}}))
    return v, lines


def main():
    fails = []
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); v = d / 'video/voice'; v.mkdir(parents=True)
        lines = [dict(p=p, s=0, sec='S', vis='', text=t, say=t) for p, t in enumerate(['Old first line.', 'A brand new story line.', 'Old second line.'])]
        (v / 'lines.json').write_text(json.dumps(lines))
        (v / 'v5_settings.json').write_text(json.dumps({'categories': {'warm': {'A': [.6, .36], 'B': [.8, .3], 'level': 0}}, 'paragraphs': {'0': 'warm', '1': 'warm', '2': 'warm'}}))
        (v / 'directed_A_job1.json').write_text('[]')
        td = d / 'takes'; (td / 'j1/wav').mkdir(parents=True)
        old = [dict(say='Old first line.', full_row=0, takes=[{}]), dict(say='Old second line.', full_row=1, takes=[{}])]
        (td / 'j1/rows.json').write_text(json.dumps(old))

        X.main(['prepare', str(d / 'video'), '--version', 'A', '--takes', '4', '--jobs', '2', '--new-only', '--takes-dir', str(td)])
        J = json.loads((v / 'v5_joined_lines.json').read_text())
        if len(J) != 3: fails.append(f'joined lines: {len(J)} passages, expected all 3')
        new = [f for f in X.jobfiles(v, 'A') if f.name != 'directed_A_job1.json']
        rows = [r for f in new for r in json.loads(f.read_text())]
        if [f.name for f in new] != ['directed_A_job2.json']: fails.append(f'new job files {[f.name for f in new]} (never over job 1, none empty)')
        if [(r['say'], r['full_row'], len(r['takes'])) for r in rows] != [('A brand new story line.', 1, 4)]: fails.append(f'voiced again or missed: {rows}')
        if rows and not all('seed' in t for t in rows[0]['takes']): fails.append('new takes carry no seed: their keys could hide an old take')

        res = {f'{k:03d}_00': dict(row=k, path=str(td / f'j1/wav/{k:03d}_00.wav')) for k in (0, 1)}
        got = {k: t['row'] for k, t in X.by_words(res, J).items()}
        if got != {'000_00': 0, '001_00': 2}: fails.append(f'old takes moved to {got}, expected the second line at passage 2')
        # v6: its own file names (--name), and a passage that holds a quote is voiced with a small change of setting
        (v / 'v6_direction.json').write_text(json.dumps({'paragraphs': [{'p': p, 'sentences': [{'s': 0, 'text': l['text'], 'tone': 'the quote: firm' if p == 1 else 'flat', 'pace': 1, 'pause_after_s': .4}]} for p, l in enumerate(lines)]}))
        (v / 'directed_A_job2.json').unlink()
        X.main(['prepare', str(d / 'video'), '--version', 'A', '--name', 'v6', '--quotes', '--takes', '2', '--jobs', '1', '--new-only', '--takes-dir', str(td)])
        if not (v / 'v6_joined_lines.json').exists(): fails.append('--name v6: joined lines not written under v6')
        q = json.loads((v / 'directed_A_job2.json').read_text())[0]['takes'][0]
        if not (q['exag'] < .6 and q['cfg'] < .36): fails.append(f'a quote passage has no change of tone: {q}')
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); v, lines = setup(d)
        # v6tools_review1 S4: fetch writes no rows.json; what the job files already hold is voiced, and a takes folder with nothing is refused
        td = d / 'takes'; (td / 'j1/wav').mkdir(parents=True)
        args = ['prepare', str(d / 'video'), '--version', 'A', '--takes', '2', '--jobs', '1', '--new-only', '--takes-dir']
        (d / 'empty').mkdir()
        if not refused(args + [str(d / 'empty')]): fails.append('S4: an empty takes folder was accepted: every passage would be voiced again')
        (td / 'j1/wav/000_00.wav').write_bytes(b'x')
        (v / 'directed_A_job1.json').write_text(json.dumps([dict(say=l['say'], full_row=k, takes=[{}]) for k, l in enumerate(lines) if k != 1]))
        X.main(args + [str(td)])
        if not refused(args + [str(td)]): fails.append(f'S4: the same words were prepared twice: {[f.name for f in X.jobfiles(v, "A")]}')
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); v, lines = setup(d)
        # v6tools_review1 S5: another --name never sends job files made under the first name; v6tools_review1 S9: --from-job past the last job is refused
        (v / 'v5_joined_lines.json').write_text('[]')
        X.main(['prepare', str(d / 'video'), '--version', 'A', '--takes', '2', '--jobs', '2'])
        ran = []
        class R: returncode, stdout, stderr = 0, 'job ok', ''
        real, X.subprocess.run = X.subprocess.run, lambda cmd, **k: ran.append(cmd) or R()
        try:
            go = ['launch', str(d / 'video'), '--version', 'A']
            if not refused(go + ['--name', 'v6']): fails.append(f'S5: --name v6 launched the v5 job files ({len(ran)} calls)')
            if not refused(go + ['--name', 'v6', '--from-job', '2']): fails.append('S5: a job file recorded as v5 launched as v6')
            if refused(go): fails.append(f'S5: the files of this name are refused: {refused(go)}')
            (v / 'directed_A_job9.json').write_text('[{}]')      # an older job file with no name recorded
            if not refused(go + ['--name', 'v6']): fails.append('S5: unrecorded files launched under another name without --from-job')
            if refused(go + ['--name', 'v6', '--from-job', '9']): fails.append('S5: an unrecorded file named with --from-job is refused')
            ran.clear()
            if not refused(go + ['--from-job', '99']): fails.append(f'S9: --from-job 99 launched nothing and reported success ({len(ran)} calls)')
        finally: X.subprocess.run = real
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); v, lines = setup(d)
        # v6tools_review1 S6: an old take not yet measured is measured against the passage with ITS words, not the one now holding its old number
        import numpy as np, soundfile as sf, scrap_check as C
        td = d / 'takes'; (td / 'j1/wav').mkdir(parents=True)
        sf.write(td / 'j1/wav/000_00.wav', np.zeros(2400, np.float32), 24000); sf.write(td / 'j1/wav/001_00.wav', np.zeros(2400, np.float32), 24000)
        (td / 'j1/rows.json').write_text(json.dumps([dict(say='Old second line.', full_row=1, takes=[{'ver': 'A'}]), dict(say='A line since cut.', full_row=2, takes=[{'ver': 'A'}])]))
        (td / 'j1/words.json').write_text(json.dumps({'000_00': [], '001_00': []}))
        J = X.passages(lines); seen, aligned = [], []
        real = X.one, C.align, C.find
        X.one = lambda f, y, W, sents, *m: seen.append(sents) or dict(acc=1)
        C.align = lambda a, sr, say: aligned.append(say) or (0, 0)
        C.find = lambda *a: []
        try:
            res = X.analyse(td, J, lines)
            if seen != [['Old second line.']] or aligned != ['Old second line.']: fails.append(f'S6: old take measured against {seen}')
            if [t['row'] for t in res.values()] != [2]: fails.append(f'S6: moved or dropped wrongly: {res}')
            # v6tools_review1 S8: a cached measure from before the scrap check is measured again, not counted as clean
            (td / 'j1/analysis.json').write_text(json.dumps({'001_00': dict(acc=1, row=2, path=str(td / 'j1/wav/000_00.wav'))}))
            C.find = lambda *a: [dict(kind='clipped-tail')]
            got = X.analyse(td, J, lines)['001_00'].get('scraps')
            if got != ['clipped-tail']: fails.append(f'S8: a cached take without scraps counts as clean: {got}')
        finally: X.one, C.align, C.find = real
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); v, lines = setup(d)
        # v6tools_review1 S7: the quote softening is asked for (--quotes); the default run of an older film is not changed by its direction file
        (v / 'v5_direction.json').write_text(json.dumps({'paragraphs': [{'p': p, 'sentences': [{'s': 0, 'text': l['text'], 'tone': 'the quote: firm', 'pace': 1, 'pause_after_s': .4}]} for p, l in enumerate(lines)]}))
        for extra, soft in (([], False), (['--quotes'], True)):
            if refused(['prepare', str(d / 'video'), '--version', 'A', '--takes', '1', '--jobs', '1'] + extra): fails.append(f'S7: {extra} refused'); continue
            t = json.loads((v / 'directed_A_job1.json').read_text())[0]['takes'][0]
            if (t['exag'] < .6) != soft: fails.append(f'S7: {extra or "default"}: quote softened = {t["exag"] < .6}, expected {soft}')
    print('\n'.join(fails) if fails else 'directed extra-passage tests: all good')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
