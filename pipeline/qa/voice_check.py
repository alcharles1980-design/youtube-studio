#!/usr/bin/env python3
"""Does the narration file agree with its timing file? (review 05 #3 and #4, 14 Dec 2026)

The renderer pads the audio (apad), so a narration that is shorter or longer than the sentences it was timed from drifts
the pictures against the voice without any error. This check compares each narration wav with the last end time
(t0 + dur) of its sentences file, and the hook's picture durations (hook_durs.json) with the hook wav. Difference over
0.5 s = FAIL. It also chooses THE narration file for a video, so the opening test and the full render play the same one:
  hook: voice/hook_mix.wav if it exists, else voice/hook.wav (video folder), else WORK/voice/hook.wav, else Hugging Face
  body: voice/body.wav (video folder), else WORK/voice/body.wav, else Hugging Face

  python3 pipeline/qa/voice_check.py content/<video> [--work WORK] [--stage opening|render]
Stage opening (default) checks the hook, and the body too when body.wav and body_sentences.json are both there; render needs both.
Exit 1 on a mismatch, a missing file, or ffprobe failing. Prints the sha256 of every file it chose."""
import hashlib, json, pathlib, subprocess, sys

TOL = 0.5          # seconds


def wav_seconds(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)], capture_output=True, text=True, timeout=120)
    try: return float(r.stdout.strip())
    except ValueError: raise SystemExit(f'VOICE CHECK: ffprobe could not read the length of {path} ({r.stderr.strip()[:120]}): is the file complete?')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def sentences_end(path):
    rows = json.load(open(path))
    if not rows: raise SystemExit(f'VOICE CHECK: {path} has no sentences')
    return max(r['t0'] + r['dur'] for r in rows)


def compare(label, wav_s, end_s, tol=TOL):
    """-> (ok, line)"""
    d = wav_s - end_s
    ok = abs(d) <= tol
    return ok, f"{'PASS' if ok else 'FAIL'} {label}: narration {wav_s:.2f} s, timings end {end_s:.2f} s, difference {d:+.2f} s (limit {tol} s)" + ('' if ok else ': the voice and the timing file are from different runs; voice the part again (assemble.py) or restore the right wav')


def media_folder(media_json):
    """The folder on Hugging Face that media.json names, or a stop when it is still the template's placeholder (review 05 #12): every tool that reads it uses this."""
    mj = pathlib.Path(media_json)
    if not mj.exists(): raise SystemExit(f'MEDIA: {mj} is missing: copy content/_template/media.json and fill in the folder')
    m = json.load(open(mj)); f = m.get('folder', '')
    if not f or '<' in f or '>' in f: raise SystemExit(f'MEDIA: {mj} still has the placeholder folder {f!r}: set it to "videos/<the video folder name>/" (python3 scripts/engine.py start does this), then upload the media to it')
    return f if f.endswith('/') else f + '/'


def pick_narration(video, work=None, part='hook', download=True):
    """The one narration file for `part` ('hook' or 'body'). Hook prefers voice/hook_mix.wav (effects and punches). Returns a Path or None."""
    video = pathlib.Path(video); work = pathlib.Path(work) if work else None
    names = ['hook_mix.wav', 'hook.wav'] if part == 'hook' else ['body.wav']
    for n in names:
        if (video / 'voice' / n).exists(): return video / 'voice' / n
    if work:
        for n in names:
            if (work / 'voice' / n).exists(): return work / 'voice' / n
    if not download: return None
    mj = video / 'media.json'
    if not mj.exists(): return None
    m = json.load(open(mj)); folder = media_folder(mj)
    from huggingface_hub import hf_hub_download
    for n in names:
        try: return pathlib.Path(hf_hub_download(m['repo_id'], folder + 'voice/' + n, repo_type='dataset', local_dir=(work or video) / 'hf'))
        except Exception as e:
            last = e
    raise SystemExit(f'VOICE CHECK: no {part} narration on disk or on Hugging Face ({type(last).__name__}): run the voice step or fetch it')


RECORD_FILES = {'opening': ['voice/hook_durs.json', 'voice/hook_words.json', 'voice/hook_sentences.json', 'voice/hook_mix.wav', 'voice/hook_punch.json', 'voice/hook_sfx.json', 'visuals/hook_page.py', 'script.md'],
                'render': ['voice/lines.json', 'voice/sentences.json', 'voice/hook_sentences.json', 'voice/hook_mix.wav', 'voice/body.wav', 'visuals/spec.py', 'visuals/hook_page.py', 'script.md']}


def input_record(video_dir, mode):
    """sha256 of every input file a rendered video is made from (the ones that exist). A fresh clone has new modification times, so freshness is
    judged on content: render_video.py writes this record beside the video; scripts/pre_albert.py compares it with the files as they are now."""
    v = pathlib.Path(video_dir)
    return {n: sha256(v / n) for n in RECORD_FILES[mode] if (v / n).exists()}


def write_record(video_file, video_dir, mode):
    rec = pathlib.Path(str(video_file) + '.inputs.json')
    rec.write_text(json.dumps({'mode': mode, 'inputs': input_record(video_dir, mode)}, indent=1)); return rec


def check(video, work=None, stage='opening', hook=None, body=None):
    """-> (ok, lines). Never downloads (pass hook / body paths that pick_narration already fetched); a missing file is a FAIL (render) or a skipped body (opening)."""
    video = pathlib.Path(video); v = video / 'voice'; ok_all, out = True, []
    hook = hook or pick_narration(video, work, 'hook', download=False)
    if hook is None: out.append('FAIL hook: no hook narration (voice/hook_mix.wav or voice/hook.wav)'); ok_all = False
    else:
        out.append(f'hook narration: {hook} sha256 {sha256(hook)[:16]}')
        hs = v / 'hook_sentences.json'
        if not hs.exists(): out.append('FAIL hook: voice/hook_sentences.json is missing'); ok_all = False
        else:
            ok, line = compare('hook', wav_seconds(hook), sentences_end(hs)); ok_all &= ok; out.append(line)
        hd = v / 'hook_durs.json'
        if hd.exists():
            durs = json.load(open(hd)).get('durs') or []
            ok, line = compare('hook pictures (sum of hook_durs.json)', wav_seconds(hook), sum(durs)); ok_all &= ok; out.append(line)
    body = body or pick_narration(video, work, 'body', download=False); bs = v / 'body_sentences.json'
    if body is None or not bs.exists():
        if stage == 'render': out.append('FAIL body: needs voice/body.wav and voice/body_sentences.json'); ok_all = False
        else: out.append('body not voiced yet (opening stage): body check skipped')
    else:
        out.append(f'body narration: {body} sha256 {sha256(body)[:16]}')
        ok, line = compare('body', wav_seconds(body), sentences_end(bs)); ok_all &= ok; out.append(line)
    return ok_all, out


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0].startswith('--'): sys.exit(__doc__)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    ok, lines = check(a[0], opt('--work'), opt('--stage', 'opening'))
    print('\n'.join(lines)); print('VOICE CHECK: ' + ('PASS' if ok else 'FAIL')); sys.exit(0 if ok else 1)
