"""Retake a few passages of a joined body without re-voicing the rest (added 17 Dec 2026; channel/PILOT_LESSONS.md row 80).

On 17 Dec 2026 ten NVIDIA passages were retaken by hand (Albert's v1 notes: dates, "CUDA"): a subset file, four jobs, a pick, then row N of
the subset mapped back to passage K by eye and copied over the previous pick folder. This tool does the two error-prone steps.

  subset   python3 pipeline/voice/retake_passages.py subset content/<video>/voice/body_joined_lines.json OUT.json --rows 14,15,30
           (or --grep "22 January" --grep CUDA: every passage whose text holds one of the words). Writes OUT.json: the chosen passages in
           order, each with "full_row" = its row K in the full file. Voice OUT.json with launch_job.py (four seeds, R13) and pick it with
           launch_job.py --collect as usual: its wav/NNN.wav are numbered by the SUBSET row N.
  swap     python3 pipeline/voice/retake_passages.py swap OUT.json FULL_PICK RETAKE_PICK NEW_PICK --lines content/<video>/voice/body_joined_lines.json   (--lines is required)
           copies FULL_PICK/wav/*.wav (the previous full pick, untouched) to NEW_PICK/wav/, then RETAKE_PICK/wav/N.wav over NEW_PICK/wav/K.wav
           for every subset row, and writes NEW_PICK/retake.json (what came from where). Refuses when NEW_PICK is FULL_PICK or RETAKE_PICK, when a pick file
           is missing, or when FULL_PICK does not hold one wav per passage. Then assemble_joined.py body ... NEW_PICK/wav OUT (README).
Keep every pick folder on Hugging Face (Greattests/youtube-studio-media videos/<folder>/voice/picks/<name>/): the 17 Dec retake needed the
16 Dec pick, which lived only in /tmp (INBOX i044). Test: tests/test_pipeline_retake.py."""
import argparse, json, pathlib, shutil, sys


def subset(full, rows=(), grep=()):
    """-> the chosen rows of FULL (a list of passages), each a copy with 'full_row'. Rows by number and by words; order kept, no repeats."""
    pick = set(int(r) for r in rows)
    pick |= {k for k, r in enumerate(full) for g in grep if g.lower() in r['text'].lower()}
    bad = [k for k in pick if not 0 <= k < len(full)]
    if bad: raise SystemExit(f'RETAKE: rows {sorted(bad)} are not in the file ({len(full)} passages, rows 0-{len(full) - 1})')
    if not pick: raise SystemExit('RETAKE: no passage chosen (give --rows or --grep)')
    return [dict(full[k], full_row=k) for k in sorted(pick)]


def swap(sub, full_pick, retake_pick, new_pick, n_full=None):
    """Build NEW_PICK from FULL_PICK with the retaken passages swapped in. -> the record written to NEW_PICK/retake.json."""
    full_pick, retake_pick, new_pick = (pathlib.Path(p).resolve() for p in (full_pick, retake_pick, new_pick))
    if new_pick == full_pick: raise SystemExit('RETAKE: NEW_PICK must be a new folder: the previous full pick is never written over')
    if new_pick == retake_pick: raise SystemExit('RETAKE: NEW_PICK must be a new folder: the retake pick is never written over')
    have = sorted((full_pick / 'wav').glob('[0-9][0-9][0-9].wav'))
    if not have: raise SystemExit(f'RETAKE: {full_pick}/wav holds no NNN.wav (give the previous full PICK folder, the one pick_takes.py wrote)')
    if n_full is not None and len(have) != n_full: raise SystemExit(f'RETAKE: {full_pick}/wav holds {len(have)} passages, the lines file {n_full}')
    miss = [f'{n:03d}.wav' for n in range(len(sub)) if not (retake_pick / 'wav' / f'{n:03d}.wav').exists()]
    if miss: raise SystemExit(f'RETAKE: {retake_pick}/wav is missing {miss} (fetch the retake picks with launch_job.py --collect first)')
    if any('full_row' not in r for r in sub): raise SystemExit('RETAKE: the subset file has rows without full_row (make it with "subset")')
    (new_pick / 'wav').mkdir(parents=True, exist_ok=True)
    for f in have: shutil.copy(f, new_pick / 'wav' / f.name)
    rec = []
    for n, r in enumerate(sub):
        k = int(r['full_row'])
        shutil.copy(retake_pick / 'wav' / f'{n:03d}.wav', new_pick / 'wav' / f'{k:03d}.wav')
        rec.append(dict(subset_row=n, full_row=k, text=r['text'][:80]))
    out = dict(full_pick=str(full_pick), retake_pick=str(retake_pick), swapped=rec)
    (new_pick / 'retake.json').write_text(json.dumps(out, indent=1))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    a = sp.add_parser('subset'); a.add_argument('full'); a.add_argument('out'); a.add_argument('--rows', default=''); a.add_argument('--grep', action='append', default=[])
    b = sp.add_parser('swap'); b.add_argument('subset'); b.add_argument('full_pick'); b.add_argument('retake_pick'); b.add_argument('new_pick'); b.add_argument('--lines', required=True, help='the full body_joined_lines.json (required: it checks the passage count of the previous pick)')
    o = ap.parse_args(argv)
    if o.cmd == 'subset':
        full = json.load(open(o.full)); sub = subset(full, [r for r in o.rows.split(',') if r.strip()], o.grep)
        pathlib.Path(o.out).write_text(json.dumps(sub, indent=1, ensure_ascii=False))
        for n, r in enumerate(sub): print(f'subset row {n:03d} = passage {r["full_row"]:03d}: {r["text"][:70]}')
    else:
        n_full = len(json.load(open(o.lines))) if o.lines else None
        rec = swap(json.load(open(o.subset)), o.full_pick, o.retake_pick, o.new_pick, n_full)
        for x in rec['swapped']: print(f'retake {x["subset_row"]:03d}.wav -> passage {x["full_row"]:03d}.wav  {x["text"]}')


if __name__ == '__main__':
    main()
