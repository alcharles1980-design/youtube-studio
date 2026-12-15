#!/usr/bin/env python3
"""The gate before anything reaches Albert (added 14 Dec 2026, after the NVIDIA opening tests v1 and v2 reached him with
faults our own checks should have caught: a date said twice, a bar off the screen, -13.4 LUFS, 3 visible changes in 25 s;
rewritten the same day after the process audit, row 13, research/process/2026-12-14_process_audit.md).

  python3 scripts/pre_albert.py content/<folder> --opening WORK/opening-test.mp4
  python3 scripts/pre_albert.py content/<folder> --render WORK/final.mp4

Paths: the repo root comes from this file, never from the current directory; the folder and the video may be relative
(resolved from where you are; the folder falls back to the repo root) or absolute. A folder or video that is not there FAILs.
Runs, in order, and stops the send on any FAIL:
  1. freshness, by CONTENT where the files record it, by modification time (with a note) where they do not:
       opening: the hook files exist (voice/hook_durs.json, voice/hook_mix.wav, voice/hook_words.json, visuals/hook_page.py);
                the voiced hook (voice/hook_sentences.json) has as many sentences as the lines of section Hook in voice/lines.json and
                says the same words (text and spoken form), or, with no
                hook_sentences.json, hook files are not older than script.md; the opening video is newer than every hook file
       render:  voice/lines.json, voice/sentences.json and visuals/spec.py exist; the video is newer than script.md, the
                lines, the timings, the picture plan and the hook page (the lines and timings are also compared by content
                by contract_check LINES / TIMINGS)
     and the newest fact review must carry "Script sha:" and "Claims sha:" of the script and ledger as they are now, stamped at launch,
     and say "Fact integrity: PASS" (pipeline/qa/versions.py; contract_check REVIEWED-VERSION); the newest scorecard (85+ with fact
     integrity PASS) and viewer test (PASS) must each carry the current "Script sha:" and pass (SCORECARD, VIEWER-TEST);
  2. ai_tells.py: the KNOWN-WRONG list and the SAME FACT TWICE (F29) list empty;
  3. contract_check.py: 0 FAIL (stage voice for an opening, which comes before the body pictures; full for a render), and
     its REVIEWED-VERSION line not a failure; LEDGER-CHANGED rows are printed for the fact-checker;
  4. pace_check.py on the video: opening 25+ visible changes a minute, no 4 s stretch; full render 15+, no 8 s stretch (P26);
  5. loudness: opening -16 LUFS +/- 1; full render inside BENCHMARK's -17 to -12, and how far from -16 it is is said.
What no script can judge is listed at the end: the showrunner looks at stills every 1-2 s and listens before sending.
Exit 0 only when every check passes."""
import json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import versions, opening_check

def run(cmd):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=ROOT, timeout=1800)
    return p.returncode, p.stdout + p.stderr

def made_date(path):
    """The date a file was made, for a rule that starts on a day (review #6, 15 Dec 2026): for a file git tracks and has not changed, the date of
    its last commit (`git log -1 --format=%cs -- file`: a clone or a checkout gives every file today's modification time, which would turn an old
    file into a new one); the modification time only when it is untracked, changed since the commit, or git cannot say."""
    import datetime
    p = pathlib.Path(path).resolve()
    try:
        tracked = versions.git('ls-files', '--error-unmatch', '--', str(p), cwd=p.parent)
        clean = versions.git('status', '--porcelain', '--', str(p), cwd=p.parent)
        if tracked.returncode == 0 and clean.returncode == 0 and not clean.stdout.strip():
            d = versions.git('log', '-1', '--format=%cs', '--', str(p), cwd=p.parent).stdout.strip()
            if d: return datetime.date.fromisoformat(d)
    except (OSError, ValueError): pass
    return datetime.date.fromtimestamp(p.stat().st_mtime)

def norm(t): return ' '.join(re.sub(r"[^a-z0-9$%.' ]", ' ', t.lower().replace('’', "'")).split())

def main():
    a = sys.argv[1:]
    usage = 'usage: python3 scripts/pre_albert.py content/<folder> --opening|--render VIDEO.mp4'
    if '--opening' not in a and '--render' not in a: sys.exit(usage + '\n\n' + __doc__)
    mode = '--opening' if '--opening' in a else '--render'; opening = mode == '--opening'
    if a.index(mode) + 1 >= len(a) or a[a.index(mode) + 1].startswith('--') or a[0].startswith('--'): sys.exit(f'PRE-ALBERT: {mode} needs a video file after it, and the folder comes first.\n{usage}')
    vpath = a[a.index(mode) + 1]
    video = pathlib.Path(vpath).resolve()                                         # a relative video path is read from where you are
    f = pathlib.Path(a[0]); folder = (pathlib.Path.cwd() / f if not f.is_absolute() and (pathlib.Path.cwd() / f).is_dir() else ROOT / f if not f.is_absolute() else f).resolve()
    bad, notes = [], []
    if not folder.is_dir() or not (folder / 'script.md').exists(): sys.exit(f'PRE-ALBERT: FAIL - no script.md in {folder}')
    if not video.is_file(): bad.append(f'FRESH: the video {video} is not there')
    script = folder / 'script.md'; st = script.stat().st_mtime
    older = lambda p, ref: p.stat().st_mtime + 1 < ref.stat().st_mtime          # p is older than ref
    # 1. freshness
    need = ['voice/hook_durs.json', 'voice/hook_mix.wav', 'voice/hook_words.json', 'visuals/hook_page.py'] if opening else ['voice/lines.json', 'voice/sentences.json', 'visuals/spec.py']
    for n in need:
        if not (folder / n).exists(): bad.append(f'FRESH: {n} is missing')
    lines = json.loads((folder / 'voice/lines.json').read_text()) if (folder / 'voice/lines.json').exists() else None
    if opening:
        hs = folder / 'voice/hook_sentences.json'
        if hs.exists() and lines:
            voiced = json.loads(hs.read_text()); hook = [r for r in lines if r.get('sec') == 'Hook']      # EVERY hook line, not a guess at how many
            if len(voiced) != len(hook): bad.append(f'FRESH: voice/hook_sentences.json has {len(voiced)} voiced hook sentences but voice/lines.json has {len(hook)} lines in the Hook: voice the hook again')
            elif norm(' '.join(r['text'] for r in voiced)) != norm(' '.join(r['text'] for r in hook)): bad.append('FRESH: voice/hook_sentences.json (the voiced hook) no longer says what the hook lines in voice/lines.json say: voice the hook again')
            elif any('say' in x and norm(x['say']) != norm(y.get('say', '')) for x, y in zip(voiced, hook)): bad.append('FRESH: the spoken form ("say": years and numbers as read aloud) of the voiced hook differs from voice/lines.json: voice the hook again')
            elif not all('say' in x for x in voiced):
                import datetime
                made = made_date(hs)
                msg = f'voice/hook_sentences.json records no "say" (the spoken form that was voiced), so years and numbers read aloud are not compared (assemble.py records it from 15 Dec 2026): voice the hook again'
                if made >= datetime.date(2026, 12, 15): bad.append('FRESH: ' + msg)
                else: notes.append('WARN: ' + msg + f' (file made {made}, before 15 Dec 2026: a warning)')
            else: notes.append(f'hook voice compared with the {len(hook)} hook lines by content and spoken form: same')
        else:
            notes.append('no voice/hook_sentences.json (or lines.json): hook files compared with script.md by modification time only')
            for n in need:
                if (folder / n).exists() and older(folder / n, script): bad.append(f'FRESH: {n} is older than script.md (made before the last edit)')
        for n in need:
            if video.is_file() and (folder / n).exists() and older(video, folder / n): bad.append(f'FRESH: the opening video is older than {n}: film it again')
    else:
        for n in need + ['script.md', 'visuals/hook_page.py']:
            if video.is_file() and (folder / n).exists() and older(video, folder / n): bad.append(f'FRESH: the video is older than {n}: render again')
        if (folder / 'visuals/spec.py').exists() and older(folder / 'visuals/spec.py', script): notes.append('visuals/spec.py is older than script.md (no content stamp: compared by modification time; contract_check checks the plan against the script)')
    for key, label, what in (('scorecard', 'SCORECARD', 'cold review (85+ and fact integrity PASS)'), ('value_review', 'VIEWER-TEST', 'viewer test (Viewer test: PASS)')):
        r = versions.review_status(folder, key); nm = r['file'].name if r['file'] else ''
        if r['state'] == 'none': bad.append(f'{label}: no {what} in audits/')
        elif r['state'] == 'unstamped': bad.append(f'{label}: {nm} has no "Script sha:" line: which script it read is not recorded (stamp at launch: versions.py stamp)')
        elif r['state'] == 'stale': bad.append(f"{label}: {nm} read script {r['stamp']}, not the current {r['now']}: the final draft has no {what}")
        elif r['verdict'] is not True: bad.append(f"{label}: {nm} is not a pass ({r['verdict_note']})")
        if r['state'] in ('current', 'current-spoken'):
            notes.append(f"{label.capitalize()} review file {nm} accepted on the " + (f"full Script sha {r['stamp']}" if r['state'] == 'current' else f"SPOKEN sha {r['spoken_stamp']} ({r['note']})"))
    # 2. ai_tells
    code, out = run([sys.executable, ROOT / 'pipeline/qa/ai_tells.py', script])
    for head, label in (('KNOWN-WRONG', 'KNOWN-WRONG'), ('SAME FACT TWICE', 'SAME FACT TWICE (F29)')):
        sec = out.split(head)[1].split('\n\n')[0] if head in out else None
        if sec is None: bad.append(f'WORDING: ai_tells printed no {label} list')
        elif re.search(r'^\s+\[', sec, re.M): bad.append(f'WORDING: ai_tells {label} list is not empty')
    # 3. contract check
    code, out = run([sys.executable, ROOT / 'pipeline/qa/contract_check.py', folder, '--stage', 'voice' if opening else 'render', '--json'])
    try: cj = json.loads(out)
    except ValueError: cj = None; bad.append('CONTRACT: contract_check crashed: ' + out.strip()[-200:])
    if cj:
        fails = [m for l, m in cj['lines'] if l == 'FAIL']
        if fails: bad.append(f"CONTRACT: {len(fails)} FAIL, first: {fails[0][:200]}")
        for l, m in cj['lines']:
            if m.startswith('REVIEWED-VERSION') and l != 'PASS': bad.append(f'REVIEWED: {m[:220]}')
            if m.startswith('LEDGER-CHANGED') and l != 'PASS': notes.append(m[:300])
    # 4. pace
    if video.is_file():
        code, out = run([sys.executable, ROOT / 'pipeline/qa/pace_check.py', video] + (['--opening'] if opening else []))
        print(out.strip())
        if code: bad.append('PACE: FAIL (see above)')
        # 5. loudness
        lufs = opening_check.loudness(video)
        if lufs is None: bad.append('LOUDNESS: not measured')
        else:
            off = lufs + 16
            print(f'loudness {lufs} LUFS ({off:+.1f} from -16)')
            if opening and abs(off) > 1: bad.append(f'LOUDNESS: {lufs} LUFS, {off:+.1f} from -16 (opening: -16 +/- 1)')
            elif not opening and not -17 <= lufs <= -12: bad.append(f'LOUDNESS: {lufs} LUFS, outside the benchmark range -17 to -12 ({off:+.1f} from -16)')
            elif not opening and abs(off) > 1: notes.append(f'loudness {lufs} LUFS is inside the benchmark range but {off:+.1f} from the -16 aim')
    print()
    for n in notes: print('NOTE', n)
    for b in bad: print('FAIL', b)
    print('Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,')
    print('nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).')
    print('PRE-ALBERT: PASS' if not bad else 'PRE-ALBERT: FAIL - do not send')
    sys.exit(0 if not bad else 1)

if __name__ == '__main__':
    main()
