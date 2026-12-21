#!/usr/bin/env python3
"""Watch a list of YouTube videos with OUR OWN watch route and keep timestamped notes (14 Dec 2026).

Albert, 14 Dec 2026: "we already have our own independent YouTube research tool, so use that." The tools in this
folder find and rank videos (prevideo.py, ytr.py). YouTube blocks full video pages from a cloud workspace, so what is
INSIDE a video is read by the watch tool (the Gemini engine watches the public video itself; setup:
projects/youtube-studio/RUNBOOK.md). This runner replaces research/video-notes/watchrun.py: it takes the list, the
output folder and the tool as arguments, picks up where it stopped, and stops cleanly at the daily limit.

usage:
  python3 pipeline/research/watch_notes.py plan LIST --out DIR [--part 600]
        how many parts the list needs, how many are done, how many are left
  python3 pipeline/research/watch_notes.py run  LIST --out DIR [--part 600] [--max 20] [--ask structure|notes]
        watch what is left, with at most --max REQUESTS in this run, failed ones counted (the free Gemini allowance
        is 20 requests a day, renewed at midnight Pacific time). Finished parts are never asked for again. A note is
        named by the seconds it covers (id_0600-0870.md), so keep one part length for one list.
  python3 pipeline/research/watch_notes.py selftest                     no network

LIST is a CSV with the columns id and minutes (research/structure/sample_A.csv), or a JSON list of
[name, id, seconds, ...] (research/video-notes/watchlist.json).
The notes are a log in the model's own words, never a transcript: they are research on what viewers expect and are
never quoted in a script (rule R9). Tool path: $WATCH_TOOL, else /home/claude/tools/claude-video/skills/watch/scripts/watch.py."""
import csv, json, math, os, pathlib, subprocess, sys, time

TOOL = os.environ.get('WATCH_TOOL', '/home/claude/tools/claude-video/skills/watch/scripts/watch.py')
ASK = {
    'structure': (
        'Log this segment of the video for a structure study. It covers {a} to {b} of the whole video; give every time as m:ss '
        'counted from the start of the WHOLE video. '
        '1) A running log: one line for every 15-20 seconds saying in your own words what is said (never quote more than a few words). '
        'Mark each number or dollar figure when it is first said, and whether a source or a date is given with it. '
        '2) If the opening is in this segment: what the first sentence does, the moment the main question or promise of the video is '
        'stated, whether the narrator lists what the video will cover, and when background or history first begins. '
        '3) Every on-screen chapter card or section title with its time, and every clear change of topic. '
        '4) Any moment that reverses or complicates the story so far, any counter-argument or risk given a fair hearing, any everyday '
        'comparison or analogy, any step-by-step explanation of how the thing works. '
        '5) Any sponsor read, any direct advice to the viewer, any call to action. '
        '6) If the end of the video is in this segment: how the last 60 seconds end it. '
        '7) One line: face on camera or voice only, and the visual style. '
        'Be factual. Write "not in this segment" where something does not occur.'),
    'notes': (
        'This segment covers {a} to {b} of the whole video. Report with timestamps: 1) key points and claims in order, with any figures '
        'stated; 2) if this segment starts at 0:00, how the first 30 seconds hook the viewer; 3) scene-by-scene visuals (charts, slides, '
        'footage, maps, animation style, on-screen text, colours); 4) pacing (how often the picture changes); 5) anything weak, unclear '
        'or missing. Concise.'),
}
WAIT, PAUSE = int(os.environ.get('WATCH_WAIT', 620)), int(os.environ.get('WATCH_PAUSE', 20))     # seconds: one request's limit; the pause before a second try
DONE = '## Answer'
QUOTA = ('rate limit', 'quota', 'http 429', 'resource_exhausted')


def clock(s): return f'{s // 60}:{s % 60:02d}'


def load(path):
    """-> [(id, seconds)] from a CSV (id, minutes) or a JSON list of [name, id, seconds, ...]. A row that cannot be read
    stops the run with its number: a video silently left out of a study is worse than no study."""
    p = pathlib.Path(path); out = []; n = 0
    if not p.is_file(): sys.exit(f'watch_notes: no list at {p}')
    try:
        if p.suffix == '.json':
            for n, r in enumerate(json.loads(p.read_text()), 1):
                if not isinstance(r, (list, tuple)) or len(r) < 3: sys.exit(f'watch_notes: {p.name} row {n} is not [name, id, seconds, ...]')
                out.append((str(r[1]).strip(), int(r[2])))
        else:
            for n, r in enumerate(csv.DictReader(open(p)), 2):
                if not (r.get('id') or '').strip() or not (r.get('minutes') or '').strip(): sys.exit(f'watch_notes: {p.name} line {n} has no id or no minutes')
                out.append((r['id'].strip(), int(round(float(r['minutes']) * 60))))
    except (ValueError, TypeError) as e: sys.exit(f'watch_notes: {p.name} row {n}: {str(e)[:80]}')
    if any(s <= 0 for _, s in out): sys.exit(f'watch_notes: {p.name} has a video with no length')
    return out


def parts(videos, part):
    """-> [(id, n, start, end)]: each video cut into pieces of at most `part` seconds; a tail shorter than 45 s joins the piece before it."""
    out = []
    for vid, secs in videos:
        cuts = list(range(0, max(secs, 1), part))
        if len(cuts) > 1 and secs - cuts[-1] < 45: cuts.pop()
        for n, a in enumerate(cuts):
            out.append((vid, n, a, secs if n == len(cuts) - 1 else cuts[n + 1]))
    return out


def note(out, p):
    """A part's file, named by the seconds it covers (id_0600-0870.md): a part length changed between runs can then never
    make one stretch of a video count for another."""
    return pathlib.Path(out) / f'{p[0]}_{p[2]:04d}-{p[3]:04d}.md'


def finished(f): return f.exists() and DONE in f.read_text()


def out_of_quota(text): return any(q in text.lower() for q in QUOTA) and DONE not in text


def cmd_plan(lst, out, part):
    ps = parts(load(lst), part); out = pathlib.Path(out)
    done = [p for p in ps if finished(note(out, p))]
    whole = {v for v, _ in load(lst)} - {p[0] for p in ps if p not in done}
    print(f'{len(load(lst))} videos, {len(ps)} parts of up to {part // 60} minutes: {len(done)} done, {len(ps) - len(done)} left; {len(whole)} video(s) complete')
    mine = {note(out, p).name for p in ps}
    other = [f.name for f in out.glob('*.md') if f.name not in mine and f.name != 'README.md'] if out.is_dir() else []
    if other: print(f'note: {len(other)} other note file(s) in {out} do not belong to this list at this part length (another part length, another list, or the older name_NN.md naming). A run here would ask for those stretches again: keep one list and one part length per folder')
    return ps, done


def cmd_run(lst, out, part, most, ask):
    if not pathlib.Path(TOOL).exists():
        sys.exit(f'watch tool not found at {TOOL}: set it up as projects/youtube-studio/RUNBOOK.md says, or set WATCH_TOOL')
    ps, done = cmd_plan(lst, out, part); out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    todo = [p for p in ps if p not in done]; made = failed = asked = row = 0
    for p in todo:
        vid, n, a, b = p
        if asked >= most: print(f'stopped at the limit for this run ({most} requests)'); break
        if row >= 3: print('stopped after three parts in a row failed: something is wrong with the tool, the key or the network'); break
        f = note(out, p); q = ASK[ask].format(a=clock(a), b=clock(b)); text = ''; capped = False
        for attempt in range(2):                           # every request counts against --max, a failed one too: the daily allowance counts requests
            if asked >= most: capped = True; break
            asked += 1
            try:
                r = subprocess.run([sys.executable, TOOL, f'https://www.youtube.com/watch?v={vid}', '--engine', 'gemini', '--start', clock(a), '--end', clock(b), '--question', q],
                                   capture_output=True, text=True, timeout=WAIT)
                text = r.stdout
            except subprocess.TimeoutExpired: text = 'timed out'
            if DONE in text or out_of_quota(text): break
            print(f'      {vid} part {n}: a try failed ({" ".join(text.split())[-160:] or "no output"})', flush=True)     # the reason is worth a line: a failed try costs a request
            busy = any(w in text.lower() for w in ('high demand', 'overloaded', 'unavailable', 'try again later'))
            time.sleep(PAUSE * 6 if busy else PAUSE)                # the model was busy (seen 14 Dec 2026): a quick second try fails the same way
        if out_of_quota(text):
            print(f'the daily allowance is used up after {made} part(s) in this run: run again after it renews (midnight Pacific time). Nothing was lost'); break
        if DONE in text: f.write_text(text); made += 1; row = 0; print(f'ok    {vid} part {n} ({clock(a)}-{clock(b)})', flush=True)
        elif capped: print(f'stopped at the limit for this run ({most} requests) before {vid} part {n} could be tried again' + (f'; its last try said: {text.strip()[-200:]}' if text.strip() else '')); break
        else: failed += 1; row += 1; print(f'FAIL  {vid} part {n} ({clock(a)}-{clock(b)}): {text.strip()[-160:]}', flush=True)
    print(f'{asked} request(s) made in this run, {made} part(s) written, {failed} failed')
    cmd_plan(lst, out, part)
    return 1 if failed else 0


def cmd_selftest():
    import tempfile
    bad = []
    ps = parts([('a', 870), ('b', 600), ('c', 620), ('d', 1236)], 600)
    # 14.5 min -> two parts; exactly 10 min -> one; a 20 s or 36 s tail joins the part before it instead of costing a call
    if [(p[0], p[2], p[3]) for p in ps] != [('a', 0, 600), ('a', 600, 870), ('b', 0, 600), ('c', 0, 620), ('d', 0, 600), ('d', 600, 1236)]:
        bad.append(f'parts are cut wrongly: {ps}')
    if clock(870) != '14:30': bad.append('clock')
    if not out_of_quota('HTTP 429: Rate limit exceeded for model x (limit: 20 requests per day on Free Tier)'): bad.append('a quota message is not recognised')
    if out_of_quota('## Answer (from Gemini)\nthe narrator says the quota was 20 cars'): bad.append('a finished note that mentions a quota is taken for a failure')
    global TOOL, PAUSE
    real = TOOL, PAUSE
    try:
        with tempfile.TemporaryDirectory() as d:
            import contextlib, io
            d = pathlib.Path(d); (d / 'l.csv').write_text('id,minutes\na,14.5\nb,10\n'); (d / 'a_0000-0600.md').write_text('# x\n## Answer (from Gemini)\nlog')
            (d / 'a_0600-0870.md').write_text('Gemini quota: rate limit')            # a failed attempt is not a finished part
            with contextlib.redirect_stdout(io.StringIO()): ps2, done = cmd_plan(d / 'l.csv', d, 600)
            if (len(ps2), len(done)) != (3, 1): bad.append(f'plan counts are wrong: {len(ps2)} parts, {len(done)} done')
            with contextlib.redirect_stdout(io.StringIO()): _, done5 = cmd_plan(d / 'l.csv', d, 300)
            if len(done5) != 0: bad.append('a ten-minute note was counted as a five-minute part: a stretch of video would never be watched')
            (d / 'bad.csv').write_text('id,minutes\na,14.5\nb,\n')
            try: load(d / 'bad.csv'); bad.append('a row with no minutes was skipped without a word')
            except SystemExit: pass
            # a stand-in for the watch tool: it logs each request and answers as the file "mode" says
            fake = d / 'fake.py'; fake.write_text('import sys, pathlib\nh = pathlib.Path(__file__).parent\nopen(h / "calls", "a").write("x")\nm = (h / "mode").read_text()\n'
                                                  'print({"ok": "# r\\n## Answer (from Gemini)\\nlog", "quota": "HTTP 429: Rate limit exceeded (limit: 20 requests per day on Free Tier)", "junk": "???"}[m])\n')
            TOOL, PAUSE = str(fake), 0; o = d / 'out'
            def go(mode, most):
                (d / 'mode').write_text(mode); (d / 'calls').write_text('')
                with contextlib.redirect_stdout(io.StringIO()): rc = cmd_run(d / 'l.csv', o, 600, most, 'structure')
                return rc, len((d / 'calls').read_text()), len(list(o.glob('*.md')))
            if go('junk', 3)[1:] != (3, 0): bad.append('--max must cap requests, failed ones too, and a failed part writes nothing')
            if go('quota', 5)[1:] != (1, 0): bad.append('the run must stop at the first allowance message without writing a file')
            if go('ok', 2) != (0, 2, 2): bad.append('two good parts should be two requests and two files')
            if go('ok', 5) != (0, 1, 3): bad.append('a finished part must never be asked for again')
    finally: TOOL, PAUSE = real
    print('\n'.join(bad) if bad else 'watch notes selftest: 11 checks pass'); return 1 if bad else 0


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    if a[0] == 'selftest': return cmd_selftest()
    opt = lambda k, d: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else d
    if a[0] in ('plan', 'run') and len(a) > 1 and (not opt('--out', '') or opt('--out', '').startswith('--')): sys.exit('watch_notes: --out DIR says where the notes are kept')
    if a[0] in ('plan', 'run') and len(a) > 1:
        try: part, most = int(opt('--part', 600)), int(opt('--max', 20))
        except ValueError: sys.exit('watch_notes: --part and --max take whole numbers')
        if not 60 <= part <= 900: sys.exit('watch_notes: --part is between 60 and 900 seconds (a whole video in one call times out)')
        if a[0] == 'plan': cmd_plan(a[1], opt('--out', ''), part); return 0
        ask = opt('--ask', 'structure')
        if ask not in ASK: sys.exit(f'watch_notes: --ask is one of {", ".join(ASK)}')
        return cmd_run(a[1], opt('--out', ''), part, most, ask)
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
