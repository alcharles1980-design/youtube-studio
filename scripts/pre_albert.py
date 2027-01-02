#!/usr/bin/env python3
"""The gate before anything reaches Albert (added 14 Dec 2026, after the NVIDIA opening tests v1 and v2 reached him with
faults our own checks should have caught: a date said twice, a bar off the screen, -13.4 LUFS, 3 visible changes in 25 s;
rewritten the same day after the process audit, row 13, research/process/2026-12-14_process_audit.md).

  python3 scripts/pre_albert.py content/<folder> --opening WORK/opening-test.mp4
  python3 scripts/pre_albert.py content/<folder> --render WORK/final.mp4

Paths: the repo root comes from this file, never from the current directory; the folder and the video may be relative
(resolved from where you are; the folder falls back to the repo root) or absolute. A folder or video that is not there FAILs.
Runs, in order, and stops the send on any FAIL:
  0. (14 Dec 2026, review 05) the narration agrees with its timing files within 0.5 s (voice_check.py); the declared NUMBER_HOLDS of the hook hold
     2.5 s with no scene change inside (opening_check.py, flaw P27); the video's bytes (sha256) are listed in media.json AND on Hugging Face
     (--offline skips the remote half with a WARN); `python3 scripts/state.py check` passes when that script exists (state files current);
     the video was made from the files as they are now (render_video.py writes <video>.inputs.json with their sha256: content, never modification time)
  1. freshness, by CONTENT where the files record it:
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
  6. (opening, 15 Dec 2026) pipeline/qa/join_check.py on voice/hook.wav: the gap and pitch step at every sentence join (flaw V13), one WARN line, never a FAIL.
What no script can judge is listed at the end: the showrunner looks at stills every 1-2 s and listens before sending.
Exit 0 only when every check passes."""
import hashlib, json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa'))
import versions, opening_check, voice_check, join_check
sys.path.insert(0, str(ROOT / 'scripts'))

def run(cmd):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=ROOT, timeout=1800)
    return p.returncode, p.stdout + p.stderr

def made_date(path):
    """The date a file was made, for a rule that starts on a day (review #6, 15 Dec 2026): for a file git tracks and has not changed, the date of
    its last commit (`git log -1 --format=%cs -- file`: a clone or a checkout gives every file today's modification time, which would turn an old
    file into a new one); None ("date unknown") when it is untracked, changed since the commit, or git cannot say: never a file time."""
    import datetime
    p = pathlib.Path(path).resolve()
    try:
        tracked = versions.git('ls-files', '--error-unmatch', '--', str(p), cwd=p.parent)
        clean = versions.git('status', '--porcelain', '--', str(p), cwd=p.parent)
        if tracked.returncode == 0 and clean.returncode == 0 and not clean.stdout.strip():
            d = versions.git('log', '-1', '--format=%cs', '--', str(p), cwd=p.parent).stdout.strip()
            if d: return datetime.date.fromisoformat(d)
    except (OSError, ValueError): pass
    return None      # untracked or changed since its commit: a file time says nothing in a fresh clone, so the date is unknown (review C: freshness is by content)

def pace_verdict(opening, code, out):
    """-> (bad line or None, note or None). The OPENING pace rule is a FAIL; the BODY rule (15 a minute, no 8 s gap) is a WARN carrying the measured number beside the
    approved pilot's, until Albert sets the band (review C 8; pipeline/qa/pace_targets.json)."""
    if not code: return None, None
    if code == 3:      # pace_check.py: not started (heavy lock or disk floor), so there is no number to warn or fail on
        why = next((l for l in out.splitlines() if 'HEAVY LOCK' in l), '').strip()
        return f'PACE: not run (heavy lock or disk floor): run this check again when the other job has ended. {why[:200]}', None
    if opening: return 'PACE: FAIL (see above)', None
    pm = json.loads((ROOT / 'pipeline/qa/pace_targets.json').read_text())['pilot_measured']['body_after_45s']
    got = re.search(r'(\d+ visible changes in [\d.]+ s = [\d.]+ a minute)', out)
    return None, (f"WARN: body pace under the R1 numbers (15 a minute, no 8 s gap): this video {got.group(1) if got else 'see above'}; the approved pilot body measures "
                  f"{pm['changes_per_minute']} a minute, longest gap {pm['longest_gap_s']} s. Albert sets the band; not a failure.")


def scene_pace(folder, video, probe=None):
    """A film made from visuals/SCENES.yaml is judged by the limits Albert accepted on 28 Dec 2026, as the render judges it (pace_probe.finished_pace), with the built page
    beside the film. -> (bad line or None, note or None), or None for every other film. Not measurable is a bad line, never a pass."""
    sys.path.insert(0, str(ROOT / 'pipeline/qa')); import scene_plan
    if not scene_plan.filmed(folder): return None
    if probe is None: import pace_probe as probe
    try:
        hook_s = float(sum(json.loads((folder / 'voice/hook_durs.json').read_text())['durs']))
        end = max(float(r['t0']) + float(r['dur']) for r in json.loads((folder / 'voice/sentences.json').read_text())) + 0.3
    except (OSError, ValueError, KeyError) as e: return f'PACE: not measured (the voice timings cannot be read: {type(e).__name__})', None
    fail, text = probe.finished_pace(video, hook_s, end, folder, video.parent); print(text)
    if fail is None: return f'PACE: not measured on this scene film: {text[-200:]}', None
    return ('PACE: FAIL under the limits Albert accepted for scene films (28 Dec 2026); see above' if fail else None), None


def media_check(folder, video, offline):
    """The same bytes must be listed in media.json and be on Hugging Face (video 2 had NOTHING there). -> (bad lines, notes)."""
    try: hf_folder = voice_check.media_folder(folder / 'media.json')
    except SystemExit as e: return [f'{e}'], []
    m = json.loads((folder / 'media.json').read_text()); digest = voice_check.sha256(video)
    hit = [p for p, v in m.get('files', {}).items() if isinstance(v, dict) and v.get('sha256') == digest]
    if not hit: return [f'MEDIA: {video.name} (sha256 {digest[:12]}) is not listed in media.json under files with that sha256: upload exactly this file to Hugging Face and list it as {{"what", "sha256", "size"}}'], []
    if offline: return [], [f'WARN: --offline: {hit[0]} is listed in media.json but was NOT checked on Hugging Face']
    try:
        try: from huggingface_hub import HfApi
        except ImportError: return [f'MEDIA: huggingface_hub is not installed, so Hugging Face could not be asked: pip install huggingface_hub, or run with --offline to skip this check with a warning'], []
        info = HfApi().get_paths_info(m['repo_id'], [hf_folder + hit[0]], repo_type='dataset')
    except Exception as e: return [f'MEDIA: could not ask Hugging Face ({type(e).__name__}): run again online, or with --offline to skip this check with a warning'], []
    if not info: return [f'MEDIA: {hf_folder + hit[0]} is listed in media.json but is NOT on Hugging Face: upload it'], []
    remote = getattr(getattr(info[0], 'lfs', None), 'sha256', None)
    if remote != digest: return [f'MEDIA: the file on Hugging Face ({hf_folder + hit[0]}) has other bytes (sha256 {str(remote)[:12]}) than this video ({digest[:12]}): upload this one'], []
    return [], [f'{video.name} is on Hugging Face as {hf_folder + hit[0]} with the same sha256']


PICTURES = ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.svg', '.mp4', '.mov', '.webm')


def norm(t): return ' '.join(re.sub(r"[^a-z0-9$%.' ]", ' ', t.lower().replace('’', "'")).split())

class Tee:
    """Print as usual and keep every line, so the run can be saved under the video's audits/ (post-mortem N17)."""
    def __init__(self, real): self.real, self.buf = real, []
    def write(self, x): self.buf.append(x); return self.real.write(x)
    def flush(self): self.real.flush()


def judged(folder, mode):
    """Record lines for the opening: the sha of what was there when this run started, so a later reader can see what has changed since. Every file of the video
    folder that git would keep (audits/, handoff/, status.md, media.json left out), the voice git ignores (hook and body), one sha over the pictures and
    clips, the newest cold and viewer reviews, and the review stamps."""
    if mode != 'opening': return []
    folder = pathlib.Path(folder).resolve()
    r = subprocess.run(['git', 'ls-files', '-z', '-c', '-o', '--exclude-standard', '--', '.'], cwd=folder, capture_output=True, text=True, env=versions.git_env(), timeout=60)
    if r.returncode: return ['- input list: not recorded (the folder is not in git)']
    files = {p: voice_check.sha256(folder / p) for p in r.stdout.split('\0') if p and (folder / p).is_file() and not p.startswith(('audits/', 'handoff/')) and p not in ('status.md', 'media.json')}
    files.update(voice_check.input_record(folder, 'opening'))
    voice = sorted((folder / 'voice').glob('hook*')) + [folder / 'voice/body.wav']
    files.update({str(p.relative_to(folder)): voice_check.sha256(p) for p in voice if p.is_file()})
    for key in ('scorecard', 'value_review'):
        f = versions.review_status(folder, key)['file']
        if f: files[f'audits/{f.name}'] = voice_check.sha256(f)
    pictures = sorted(p for d in ('visuals', 'clips') for p in (folder / d).rglob('*') if p.suffix.lower() in PICTURES and p.is_file() and not {'versions', '__pycache__'} & set(p.relative_to(folder).parts))
    files['pictures'] = hashlib.sha256('\n'.join(f'{p.relative_to(folder)} {voice_check.sha256(p)}' for p in pictures).encode()).hexdigest()
    stamps = [(l, x) for l, x in versions.stamp_lines(folder) if l not in ('Revision', 'Claims blob')] + [('Brief sha', versions.brief_sha(folder))]
    return [f'- input {k}: {v}' for k, v in sorted(files.items())] + [f'- stamp {l}: {x}' for l, x in stamps]


def accepted(folder, key):
    """The voice check's own PASS line when Albert's recorded yes accepts this review as it stands, else ''. One function reads his yes, here too (P140: this page asked for a round he had closed)."""
    import contract_check
    out = []; contract_check.check_cold_viewer(pathlib.Path(folder).resolve(), lambda l, m: out.append((l, m)), 'voice')
    return next((m for l, m in out if l == 'PASS' and m.startswith(key.upper() + ':') and 'Albert accepted' in m), '')


def save_record(folder, video, mode, text, passed, read=()):
    """audits/<date>_pre_albert_<opening|render>.md: the full output, the file's sha256, where it is stored, the contact sheet. A 'PASS' in status.md points here."""
    from clock import today, stamp
    try:
        mj = json.loads((folder / 'media.json').read_text()); digest = voice_check.sha256(video) if video.is_file() else '(no file)'
        hit = [p for p, v in mj.get('files', {}).items() if isinstance(v, dict) and v.get('sha256') == digest]
        where = f"Hugging Face {mj.get('repo_id')} {mj.get('folder')}{hit[0]}" if hit else 'not listed in media.json'
    except (OSError, ValueError): digest = voice_check.sha256(video) if video.is_file() else '(no file)'; where = 'no readable media.json'
    sheet = next((str(c) for c in (video.with_name(video.stem + '-contact.jpg'), video.parent / 'opening-test-contact.jpg') if c.exists()), 'none found next to the video')
    out = folder / 'audits' / f'{today().isoformat()}_pre_albert_{mode}.md'; out.parent.mkdir(exist_ok=True)
    out.write_text(f"# pre_albert {mode}: {'PASS' if passed else 'FAIL'} ({stamp()})\n\n- video: {video}\n- sha256: {digest}\n- stored: {where}\n- contact sheet: {sheet}\n{''.join(x + chr(10) for x in read)}\n```\n{text}\n```\n")
    return out


def main():
    a = sys.argv[1:]
    usage = 'usage: python3 scripts/pre_albert.py content/<folder> --opening|--render VIDEO.mp4'
    if '--opening' not in a and '--render' not in a: sys.exit(usage + '\n\n' + __doc__)
    mode = '--opening' if '--opening' in a else '--render'; opening = mode == '--opening'
    tee = Tee(sys.stdout); sys.stdout = tee
    if a.index(mode) + 1 >= len(a) or a[a.index(mode) + 1].startswith('--') or a[0].startswith('--'): sys.exit(f'PRE-ALBERT: {mode} needs a video file after it, and the folder comes first.\n{usage}')
    vpath = a[a.index(mode) + 1]
    video = pathlib.Path(vpath).resolve()                                         # a relative video path is read from where you are
    f = pathlib.Path(a[0]); folder = (pathlib.Path.cwd() / f if not f.is_absolute() and (pathlib.Path.cwd() / f).is_dir() else ROOT / f if not f.is_absolute() else f).resolve()
    bad, notes = [], []
    if not folder.is_dir() or not (folder / 'script.md').exists(): sys.exit(f'PRE-ALBERT: FAIL - no script.md in {folder}')
    try: read = judged(folder, mode.lstrip('-'))      # before the checks run: what they are about to read
    except (OSError, ValueError): read = []
    if not video.is_file(): bad.append(f'FRESH: the video {video} is not there')
    script = folder / 'script.md'
    offline = '--offline' in a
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
                if made is None: bad.append('FRESH: ' + msg + ' (date unknown: git has no unchanged commit of this file, so it cannot be shown to predate 15 Dec 2026)')
                elif made >= datetime.date(2026, 12, 15): bad.append('FRESH: ' + msg)
                else: notes.append('WARN: ' + msg + f' (file made {made}, before 15 Dec 2026: a warning)')
            else: notes.append(f'hook voice compared with the {len(hook)} hook lines by content and spoken form: same')
        else:
            bad.append('FRESH: no voice/hook_sentences.json (or voice/lines.json): nothing says the hook voice matches the script; voice the hook (assemble.py / assemble_joined.py) so it records its sentences')
    # what the video was made from, by content (a fresh clone has new modification times)
    if video.is_file():
        recf = pathlib.Path(str(video) + '.inputs.json')          # named for THIS film, never any record in the folder (review C 4)
        rec = json.loads(recf.read_text()) if recf.exists() else None
        if rec is None: bad.append(f"MADE-FROM: no {video.name}.inputs.json (render_video.py writes one per film with the sha256 of every input): film or render again with render_video.py so the video is tied to its inputs")
        elif rec.get('mode') != ('opening' if opening else 'render'): bad.append(f"MADE-FROM: {recf.name} is a record of a {rec.get('mode')} film, not of this {'opening' if opening else 'render'}")
        elif rec.get('film') != video.name or rec.get('film_sha256') != voice_check.sha256(video): bad.append(f"MADE-FROM: {recf.name} describes another film ({rec.get('film')}, sha256 {str(rec.get('film_sha256'))[:12]}), not these bytes ({voice_check.sha256(video)[:12]}): film again")
        else:
            sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import voice_sound
            if rec.get('voice_sound', 'raw') != voice_sound.setting(folder): bad.append('MADE-FROM: the voice in this film does not have the sound in force (pipeline/render/engine/voice_sound.py): film it again')
            was = rec['inputs']; now = voice_check.input_record(folder, 'opening' if opening else 'render')
            for n in sorted(set(was) | set(now)):
                if n not in was: bad.append(f'MADE-FROM: {n} exists now but the video was made without it: film again')
                elif n not in now: bad.append(f'MADE-FROM: {n} was used for the video and is gone: restore it or film again')
                elif was[n] != now[n]: bad.append(f'MADE-FROM: {n} changed after the video was made (sha256 differs): film it again')
            for part, nr in sorted((rec.get('narration') or {}).items()): notes.append(f"narration used for the {part}: {nr['file']} (sha256 {nr['sha256'][:12]}), from {nr['from']}")
            if not any(x.startswith('MADE-FROM') for x in bad): notes.append(f'{video.name} was made from exactly the current {len(now)} input files (by sha256, {recf.name})')
    for key, label, what in (('scorecard', 'SCORECARD', 'cold review (85+ and fact integrity PASS)'), ('value_review', 'VIEWER-TEST', 'viewer test (Viewer test: PASS)')):
        r = versions.review_status(folder, key); nm = r['file'].name if r['file'] else ''
        if r['state'] == 'none': bad.append(f'{label}: no {what} in audits/')
        elif r['state'] == 'unstamped': bad.append(f'{label}: {nm} has no "Script sha:" line: which script it read is not recorded (stamp at launch: versions.py stamp)')
        elif (r['state'] == 'stale' or r['verdict'] is not True) and accepted(folder, key): notes.append(accepted(folder, key))      # P140
        elif r['state'] == 'stale': bad.append(f"{label}: {nm} read script {r['stamp']}, not the current {r['now']}: the final draft has no {what}")
        elif r['verdict'] is not True: bad.append(f"{label}: {nm} is not a pass ({r['verdict_note']})")
        if r['state'] in ('current', 'current-spoken', 'current-accepted'):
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
        for m in fails[:8]: bad.append(f"CONTRACT: {m[:260]}")           # every contract FAIL by name (a review not saved through the tool must be seen, not hidden behind a count)
        if len(fails) > 8: bad.append(f"CONTRACT: and {len(fails) - 8} more FAIL lines: python3 pipeline/qa/contract_check.py <folder> --stage voice")
        for l, m in cj['lines']:
            if m.startswith('REVIEWED-VERSION') and l != 'PASS': bad.append(f'REVIEWED: {m[:220]}')
            if m.startswith('LEDGER-CHANGED') and l != 'PASS': notes.append(m[:300])
            if 'opening approved by Albert' in m: notes.append(m.removeprefix('NOTE ')[:300])
    # 4. pace
    if video.is_file():
        scene = None if opening else scene_pace(folder, video)
        if scene: pb, pn = scene
        else:
            code, out = run([sys.executable, ROOT / 'pipeline/qa/pace_check.py', video] + (['--opening'] if opening else []))
            print(out.strip())
            pb, pn = pace_verdict(opening, code, out)
        if pb: bad.append(pb)
        if pn: notes.append(pn)
        # 5. loudness
        lufs = opening_check.loudness(video)
        if lufs is None: bad.append('LOUDNESS: not measured')
        else:
            off = lufs + 16
            print(f'loudness {lufs} LUFS ({off:+.1f} from -16)')
            if opening and abs(off) > 1: bad.append(f'LOUDNESS: {lufs} LUFS, {off:+.1f} from -16 (opening: -16 +/- 1)')
            elif not opening and not -17 <= lufs <= -12: bad.append(f'LOUDNESS: {lufs} LUFS, outside the benchmark range -17 to -12 ({off:+.1f} from -16)')
            elif not opening and abs(off) > 1: notes.append(f'loudness {lufs} LUFS is inside the benchmark range but {off:+.1f} from the -16 aim')
    # 6. narration against its timing files (review 05 #3): a drift pads silently in the render
    try: ok, vl = voice_check.check(folder, None, 'opening' if opening else 'render')
    except SystemExit as e: ok, vl = False, [f'FAIL {e}']
    for l in vl:
        if l.startswith('FAIL'): bad.append('VOICE: ' + l[5:])
        elif l.startswith('PASS') or l.startswith('NOTE'): notes.append(l[5:] if l.startswith('NOTE ') else l)
    # 7. numbers and comparisons in the hook hold 2.5 s (flaw P27)
    if video.is_file() and (folder / 'visuals/hook_page.py').exists():
        ok, hl = opening_check.check_holds(video, folder)
        if not ok: bad.append('P27: ' + ' | '.join(x.strip() for x in hl))
        else: notes += [x.strip() for x in hl]
    # 7b. sentence joins in the hook narration (flaw V13; coach 15 Dec 2026): a WARN line only, never a FAIL, until Albert sets the standard
    if opening:
        try: notes.append(join_check.for_folder(folder)[1].splitlines()[-1])
        except Exception as e: notes.append(f'WARN join_check could not measure the hook joins ({type(e).__name__}: {e}) (V13)')
    # 8. the same bytes on Hugging Face and in media.json (review 05 #12): nothing reaches Albert that exists on one machine only
    if video.is_file():
        mb, mn = media_check(folder, video, offline); bad += mb; notes += mn
    # 9. the state files are current (scripts/state.py, written by another builder; exit 0 = current)
    if (ROOT / 'scripts/state.py').exists():
        code, out = run([sys.executable, ROOT / 'scripts/state.py', 'check'])
        if code: bad.append('STATE: state files are stale: run python3 scripts/state.py write')
    print()
    for n in notes: print('NOTE', n)
    for b in bad: print('FAIL', b)
    print('Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,')
    print('nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).')
    print('PRE-ALBERT: PASS' if not bad else 'PRE-ALBERT: FAIL - do not send')
    sys.stdout = tee.real
    try: print('record saved:', save_record(folder, video, mode.lstrip('-'), ''.join(tee.buf), not bad, read))
    except OSError as e: print(f'WARN: could not save the record under audits/ ({e})')
    sys.exit(0 if not bad else 1)

if __name__ == '__main__':
    main()
